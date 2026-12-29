"""Verify the audio-review attestation against the exact rendered master.

No network or credentials. An audio pass is necessary, never sufficient for release.
"""
from datetime import date
from pathlib import Path
import hashlib
import json
import math

START = date(2026, 12, 30)
MODEL = 'gemini-3.1-flash-lite'
VERSION = 1
MAX_ASR_WER = .15
MAX_AUDIO_WER = .20
CHECKS = ('technical', 'speech_matches', 'shot_sync', 'early_answer_speech',
          'intelligible', 'pronunciation', 'natural_delivery', 'energetic',
          'not_rushed_or_clipped', 'speech_over_backing', 'ending_clear')

def required(key):
    return date.fromisoformat(key[:10]) >= START

def digest(path):
    sha=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):sha.update(chunk)
    return sha.hexdigest()

def verify(folder,key):
    """Check a small, fail-closed attestation; never execute artifact content."""
    folder=Path(folder)
    if not required(key):return None
    paths=[folder/p for p in ('short.mp4','meta.json','audio_review.json')]
    if any(x.is_symlink() or not x.is_file() for x in paths):
        raise ValueError('Missing audio-review evidence')
    media,meta_file,proof_file=paths
    if not 100000<media.stat().st_size<120000000 or meta_file.stat().st_size>=20000 or proof_file.stat().st_size>=8192:
        raise ValueError('Invalid audio-review artifact sizes')
    proof=json.loads(proof_file.read_bytes())
    meta=json.loads(meta_file.read_bytes())
    fields={'version','status','model','day','master_sha256','meta_sha256','asr_wer','audio_wer','checks'}
    if set(proof)!=fields or type(proof['version']) is not int or proof['version']!=VERSION or proof['status']!='passed' or proof['model']!=MODEL or proof['day']!=key:
        raise ValueError('Wrong audio-review attestation')
    if meta.get('day')!=key or meta.get('file')!='mydiary-'+key+'.mp4' or not 50<=meta.get('duration',0)<=59:
        raise ValueError('Wrong audio-reviewed master')
    if proof['master_sha256']!=meta.get('sha256') or proof['master_sha256']!=digest(media) or proof['meta_sha256']!=digest(meta_file):
        raise ValueError('Audio evidence refers to a different master')
    for field,limit in [('asr_wer',MAX_ASR_WER),('audio_wer',MAX_AUDIO_WER)]:
        x=proof[field]
        if type(x) not in (float,int) or not math.isfinite(x) or not 0<=x<=limit:
            raise ValueError('Audio transcript mismatch')
    if set(proof['checks'])!=set(CHECKS) or not all(proof['checks'][x] is True for x in CHECKS):
        raise ValueError('Audio review not fully passed')
    return proof
