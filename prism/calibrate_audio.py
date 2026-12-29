"""Blind good/bad calibration for the free audio review gate; never publishes."""
from pathlib import Path
import tempfile
import subprocess
import wave

import numpy as np
from voice import load
from render import youthful_take
from audio_review import whisper, gemini, compare_gemini, technical, wer, RATE, MAX_ASR_WER

SCRIPT='Whoa, look at those three bright blue blocks! Here is the surprise: the copper wheel moves north.'
def encode(src,dest):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(src),
                    '-af','loudnorm=I=-16:TP=-1.5:LRA=9','-ar',str(RATE),'-ac','1',
                    '-c:a','pcm_s16le',str(dest)],check=True,timeout=30)

def save(path,x,sr):
    with wave.open(str(path),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr)
        f.writeframes((np.clip(x,-1,1)*32760).astype('<i2').tobytes())

def assert_fails(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('Defective sample was accepted')

def main():
    if Path('PAUSE').exists() or Path('prism/PAUSE').exists():raise SystemExit('Paused')
    voice=load()
    first,sr=voice.create('Whoa, look at those three bright blue blocks!',voice='bm_george',speed=1.04,lang='en-gb')
    last,sr2=voice.create('Here is the surprise: the copper wheel moves north.',voice='bm_george',speed=1.04,lang='en-gb')
    if sr!=sr2 or sr!=24000:raise ValueError('Unexpected voice sample rate')
    first=youthful_take(first,'hook');last=youthful_take(last,'takeaway')
    good=np.concatenate([first,last])
    # Includes the same full duration, but the conclusion is cut off and replaced with silence.
    bad=np.concatenate([first,np.zeros_like(last)])
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);rawg=d/'raw-good.wav';rawb=d/'raw-bad.wav';g=d/'good.wav';b=d/'bad.wav'
        save(rawg,good,sr);save(rawb,bad,sr);encode(rawg,g);encode(rawb,b)
        technical(g,len(good)/sr)
        assert_fails(lambda:technical(b,len(bad)/sr))
        good_words=whisper(g)
        if wer(SCRIPT,' '.join(w for _,_,w in good_words))>MAX_ASR_WER:
            raise ValueError('Clean calibration speech not recognised by ASR')
        bad_words=whisper(b)
        if wer(SCRIPT,' '.join(w for _,_,w in bad_words))<=MAX_ASR_WER:
            raise ValueError('ASR failed to detect missing conclusion')
        # Neither ASR nor the audio reviewer is given the expected script.
        compare_gemini(SCRIPT,gemini(g))
        # Require an actual complete service response for the defective input, not an outage.
        bad_rating=gemini(b)
        assert_fails(lambda:compare_gemini(SCRIPT,bad_rating))
    print('Calibration passed: good sample recognised and defective missing ending rejected by signal, ASR and audio listening checks.')

if __name__=='__main__':main()
