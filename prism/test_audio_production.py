"""Offline tests; only test tones, not a musical composition. Never publishes."""
import tempfile
from pathlib import Path
import numpy as np
from audio_production import PROFILE,SR,profile,speed,adult_take,load_bed,mix_bed,combine

def reject(fn):
    try:fn()
    except (ValueError,FileNotFoundError):return
    raise AssertionError("Defective input was accepted")

def test():
    assert profile({}) is None and profile({"audio_profile":PROFILE}) == PROFILE
    reject(lambda:profile({"audio_profile":"unknown"}))
    assert all(1.0<=speed(s)<=1.12 for s in ("hook","why","reveal","takeaway"))
    # Non-musical steady calibration signal verifies native-pitch processing.
    t=np.arange(2*SR)/SR
    x=(.1*np.sin(2*np.pi*173*t)).astype(np.float32)
    y=adult_take(x)
    assert len(y)==len(x)
    assert np.argmax(abs(np.fft.rfft(y)))==np.argmax(abs(np.fft.rfft(x)))
    assert np.max(abs(y))<=.79
    reject(lambda:adult_take(np.zeros(2*SR)))
    reject(lambda:adult_take(np.array([float("nan")] * SR)))
    bed=load_bed()
    assert 59*SR<=len(bed)<=61*SR
    cuts=[0,90,180]
    underscored=mix_bed(bed,cuts,30,[y,y])
    unducked=mix_bed(bed,cuts,30,[y,y],preview=True)
    assert len(underscored)==len(unducked)==6*SR
    assert np.allclose(underscored[SR//2:SR],unducked[SR//2:SR]*.52,atol=1e-7)
    assert np.isfinite(combine(bed,cuts,30,[y,y])).all()
    assert underscored[0]==0 and underscored[-1]==0
    reject(lambda:mix_bed(bed,[0,30],30,[y]))
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);(d/"bright-groove.ogg.b64").write_text("T2dnUw==")
        (d/"bright-groove.sha256").write_text("0"*64)
        reject(lambda:load_bed(d))
    print("Adult audio profile tests passed (actual original bed decoded)")
if __name__=="__main__":test()
