"""Offline unit tests; no key, network, model downloads, or publishing."""
import json
import hashlib
from pathlib import Path
import tempfile
from audio_gate import CHECKS, MODEL, VERSION, verify
from audio_review import (REVIEW_CHECKS, wer, speech_checks, compare_gemini, parse_gemini)

def rejects(f):
    try:f()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError('Invalid evidence passed')

def run():
    assert wer('Three blue blocks.', '3 blue blocks')==0
    assert wer('a b c','a c')==1/3
    assert wer('a b','a b c')==.5
    expected=['Look here']*18
    cuts=[0,84,171,258]+[258+90*i for i in range(1,16)]
    meta=dict(narration_script=expected,start_frames=cuts)
    heard=[]
    for a in cuts[:-1]:heard.extend([(a/30+.1,a/30+.35,'Look'),(a/30+.4,a/30+.65,' here')])
    assert speech_checks(meta,heard)==0
    rejects(lambda:speech_checks(meta,heard[:2]+heard[4:]))
    slipped=heard.copy();slipped[3]=(5.0,6.1,' here')
    rejects(lambda:speech_checks(meta,slipped))
    ans=dict.fromkeys(REVIEW_CHECKS,True)|{'transcript':'Three blue blocks'}
    assert compare_gemini('Three blue blocks',ans)==0
    broken=dict(ans,ending_clear=False);rejects(lambda:compare_gemini('Three blue blocks',broken))
    rejects(lambda:compare_gemini('Three blue blocks',dict(ans,transcript='')))
    response={'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':json.dumps(ans)}]}}]}
    assert parse_gemini(response)==ans
    rejects(lambda:parse_gemini({'candidates':[]}))
    rejects(lambda:parse_gemini({'candidates':[{'finishReason':'MAX_TOKENS'}]}))
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);key='2026-12-30-2'
        (d/'short.mp4').write_bytes(b'0000ftyp'+bytes(110000))
        sha=hashlib.sha256((d/'short.mp4').read_bytes()).hexdigest()
        meta={'day':key,'file':'mydiary-'+key+'.mp4','duration':55,'sha256':sha}
        raw=json.dumps(meta).encode();(d/'meta.json').write_bytes(raw)
        proof=dict(version=VERSION,status='passed',model=MODEL,day=key,master_sha256=sha,
                   meta_sha256=hashlib.sha256(raw).hexdigest(),asr_wer=.02,audio_wer=.05,
                   checks=dict.fromkeys(CHECKS,True))
        p=d/'audio_review.json';rejects(lambda:verify(d,key))
        p.write_text(json.dumps(proof));assert verify(d,key)==proof
        for bad in (dict(proof,meta_sha256='wrong'),dict(proof,master_sha256='wrong'),
                    dict(proof,checks=dict(proof['checks'],ending_clear=False)),
                    dict(proof,audio_wer=.99),dict(proof,asr_wer=True),dict(proof,model='wrong')):
            p.write_text(json.dumps(bad));rejects(lambda:verify(d,key))
    print('Audio review gate unit tests passed')
if __name__=='__main__':run()
