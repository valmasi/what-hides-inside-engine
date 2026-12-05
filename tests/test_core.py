"""Credential-free tests: contracts, alignment, captions, policy gates, failure injection."""
import json
import subprocess
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf
import yaml

from studio import align, audio, captions, policy, qa
from studio.spec import Episode, EvidenceLedger

ROOT = Path(__file__).resolve().parents[1]


def test_all_episodes_and_ledgers_validate():
    eps = list(ROOT.glob("episodes/**/episode.yml"))
    assert eps
    for p in eps:
        Episode(**yaml.safe_load(p.read_text(encoding="utf-8")))
    for p in ROOT.glob("episodes/*/evidence.yml"):
        EvidenceLedger(**yaml.safe_load(p.read_text(encoding="utf-8")))


def test_ledger_rejects_unknown_source():
    with pytest.raises(Exception):
        EvidenceLedger(pilot="B", sources=[], claims=[{"id": "B-001", "narration": "x", "sources": ["nope"], "support": "y"}])


def test_bad_episode_rejected():
    with pytest.raises(Exception):
        Episode(id="B-x", pilot="B", kind="short", title_working="t", composition="c", width=1920, height=1080,
                scenes=[{"id": "a", "component": "A"}])
    with pytest.raises(Exception):  # duplicate scene ids
        Episode(id="B-x", pilot="B", kind="long", title_working="t", composition="c",
                scenes=[{"id": "a", "component": "A"}, {"id": "a", "component": "B"}])


def test_display_words_cues_and_pronunciations():
    words, cues = align.split_display("Tap [[tap]] for £4.50, then [[end]] done.", {"£4.50": "four pounds fifty"})
    assert [w.text for w in words] == ["Tap", "for", "£4.50,", "then", "done."]
    assert words[2].spoken == "four pounds fifty,"
    assert cues == {"tap": 1, "end": 4}


def test_alignment_handles_split_and_missing_tokens():
    words, _ = align.split_display("The issuer approves it", {})
    toks = [("The", 0.0, 0.2), ("issu", 0.2, 0.4), ("er", 0.4, 0.6), ("it", 1.2, 1.4)]  # "approves" never timed
    align.align(words, toks)
    assert words[1].start == 0.2 and words[1].end == 0.6
    assert 0.6 <= words[2].start <= words[2].end <= 1.2
    assert words[3].start == 1.2


def test_caption_cues_are_ordered_and_short():
    tl = {"fps": 30, "scenes": [{"from": 0, "words": [{"w": w, "s": i * 0.4, "e": i * 0.4 + 0.35} for i, w in enumerate(
        "This is a fairly long sentence that should wrap across two caption lines. And then another.".split())]}]}
    cs = captions.cues(tl)
    assert all(a < b for a, b, _ in cs)
    assert all(cs[i][1] <= cs[i + 1][0] for i in range(len(cs) - 1))
    assert all(len(line) <= 42 for _, _, t in cs for line in t.split("\n"))


def test_wer():
    assert captions.wer(["a", "b", "c"], ["a", "b", "c"]) == 0
    assert captions.wer(["a", "b", "c", "d"], ["a", "x", "c", "d"]) == 0.25


def test_policy_blocks_spend_upload_and_minutes():
    # test the gates against a policy with no owner approvals, whatever the live config has approved
    live = policy.load_policy()
    pol = dict(live, approvals=dict(live["approvals"], spend_gbp_authorised=0.0, private_test_uploads=False,
                                    public_release=[]))
    with pytest.raises(policy.PolicyError):
        policy.require_spend(1.0, pol)
    with pytest.raises(policy.PolicyError):  # over the per-job cap even when spending is authorised
        policy.require_spend(live["budget"]["per_job_cap_gbp"] + 1, dict(live, approvals=dict(live["approvals"], spend_gbp_authorised=5.0)))
    with pytest.raises(policy.PolicyError):
        policy.require_upload("B-contactless", "private", pol)
    with pytest.raises(policy.PolicyError):
        policy.require_upload("B-contactless", "public", pol)
    with pytest.raises(policy.PolicyError):  # exhausted minutes budget
        policy.require_minutes(pol["budget"]["actions_minutes_monthly_cap"] - 5, 30, pol)
    policy.require_minutes(0, 20, pol)  # admitted


def test_pause_file_blocks(tmp_path, monkeypatch):
    pol = dict(policy.load_policy())
    pol["switches"] = dict(pol["switches"], pause=True)
    with pytest.raises(policy.PolicyError):
        policy.require_not_paused(pol)


def test_music_and_sfx_are_deterministic_and_bounded():
    a = audio.music_bed(6.0, "curious", 1)
    b = audio.music_bed(6.0, "curious", 1)
    assert np.allclose(a, b) and np.abs(a).max() <= 0.51
    assert np.allclose(audio.sfx("beep"), audio.sfx("beep"))


def test_mix_hits_loudness_target(tmp_path):
    sr = audio.SR
    t = np.arange(int(8 * sr)) / sr
    voice = (0.2 * np.sin(2 * np.pi * 220 * t) * (np.sin(2 * np.pi * 0.5 * t) > 0)).astype("float32")
    sf.write(tmp_path / "stem_voice.wav", np.stack([voice, voice], 1), sr)
    sf.write(tmp_path / "stem_fx.wav", np.zeros((len(t), 2), "float32"), sr)
    sf.write(tmp_path / "stem_music.wav", audio.music_bed(8.0), sr)
    m = audio.mix(tmp_path, music_db=-20)
    assert abs(m["integrated_lufs"] + 14) < 1.5
    assert m["true_peak_dbtp"] <= -0.8


def test_qa_gates_fail_on_wrong_resolution_and_missing_review(tmp_path):
    v = tmp_path / "x.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30:d=3", "-f", "lavfi",
                    "-i", "sine=d=3", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(v)], check=True)
    (tmp_path / "timeline.json").write_text(json.dumps({"seconds": 3.0, "fps": 30, "scenes": []}))
    rep = qa.run(v, tmp_path / "ep", tmp_path, "long")
    res = {g["gate"]: g["result"] for g in rep["gates"]}
    assert res["resolution"] == "FAIL"
    assert res["owner_final_review"] == "FAIL"
    assert not rep["publishable"]


def test_storage_refuses_mismatched_checksum(monkeypatch, tmp_path):
    from studio import storage
    f = tmp_path / "a.bin"
    f.write_bytes(b"hello")
    g = storage.Gateway("https://example.invalid", "t")
    calls = []
    def fake(method, path, params, data=None, headers=None, retries=4):
        calls.append(path)
        if path == "/api/head":
            return None if calls.count("/api/head") == 1 else {"size": 5, "sha256": "corrupted"}
        return {}
    monkeypatch.setattr(g, "_req", fake)
    with pytest.raises(RuntimeError):
        g.put(f, "k")


def test_storage_skips_identical_upload(monkeypatch, tmp_path):
    from studio import storage
    f = tmp_path / "a.bin"
    f.write_bytes(b"hello")
    g = storage.Gateway("https://example.invalid", "t")
    digest = qa.sha256(f)
    monkeypatch.setattr(g, "_req", lambda m, p, q, data=None, headers=None, retries=4: {"size": 5, "sha256": digest} if p == "/api/head" else pytest.fail("uploaded twice"))
    assert g.put(f, "k")["skipped"]


def test_caption_check_ignores_number_and_spelling_forms():
    ref = captions._tokens("around two hundred and forty thousand particles per litre, one nanometre")
    hyp = captions._tokens("around 240,000 particles per liter, 1 nanometer")
    assert captions.wer(ref, hyp) == 0


def test_shorts_audit_sees_local_pops():
    """A pop-in covering one small region counts as a change; caption-band flicker and slow drift do not."""
    import importlib.util
    import numpy as np
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("sa", Path(__file__).resolve().parents[1] / "scripts" / "shorts_audit.py")
    sa = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sa)
    n = 40
    fr = np.full((n, sa.DH, sa.DW), 60, dtype=np.uint8)
    for i in range(n):
        fr[i] += np.uint8(i // 4)               # slow global drift: ~0.25 grey levels a frame
        fr[i, 115:120, :] = 255 if i % 2 else 0  # caption highlight flicker (masked)
    fr[10:, 20:40, 30:50] = 230                  # a pop-in at frame 10 (1.0 s)
    fr[25:, 60:70, 10:20] = 0                    # a small stamp at frame 25 (2.5 s)
    t = sa.change_times(sa.block_diffs(fr))
    assert t == [1.0, 2.5]
