import sys,os,tempfile,hashlib,json
from datetime import datetime,timedelta
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import active,plan,START,LONDON,STYLES,HOURS,LANES,duration_limits,block_only,daily_limit,TWO_SLOT_START
import publish
def tests():
    assert duration_limits('2026-12-22-3')==(21,37)
    assert duration_limits('2026-12-22-5')==(21,37)
    assert duration_limits('2026-12-22-4')==(50,59)
    assert all(duration_limits(f'2026-12-23-{i}')==(50,59) for i in range(1,6))
    cases={}
    for n in range(1,5):
        for i,hour in enumerate(HOURS,1):
            date=START+timedelta(days=n)
            key=f'{date}-{i}'
            noon=datetime(date.year,date.month,date.day,hour,10,tzinfo=LONDON)
            assert active(key,noon) and not active(key,noon-timedelta(minutes=11))
            assert not active(key,noon+timedelta(days=1))
            p=plan(key)
            cases[key]=(p['style'],p['lane'],hour)
    for i,j in [(0,1),(0,2),(1,2)]:
        assert len({(r[i],r[j]) for r in cases.values()})==16
    for key in ['2026-12-21-1','2026-12-25','2026-12-26-6','2026-12-21-5','2026-12-20-2']:
        try:plan(key)
        except ValueError:pass
        else:raise AssertionError
    for date in ('2026-12-22','2026-12-27','2026-12-28','2027-03-28','2027-10-31'):
        assert plan(date+'-5')['style']=='block3d'
        for hour in range(24):
            for minute in (0,59):
                now=datetime.fromisoformat(date).replace(hour=hour,minute=minute,tzinfo=LONDON)
                slots=[i for i in range(1,6) if active(f'{date}-{i}',now)]
                expect=0 if hour<7 else 1 if hour<12 else 2 if hour<15 else 5 if hour<18 else 3 if hour<22 else 4
                if now.date()>=TWO_SLOT_START and expect not in (2,3):expect=0
                assert slots==([expect] if expect else []),now
        assert daily_limit(datetime.fromisoformat(date).date())==(2 if date>='2026-12-28' else 5)
    assert plan('2026-12-27-3')['style'] in STYLES
    assert plan('2026-12-27-4')['style']=='block3d'
    for date in ('2026-12-28','2027-03-28','2027-10-31'):
        assert all(plan(f'{date}-{i}')['style']=='block3d' for i in range(1,6))
        assert {plan(f'{date}-{i}')['lane'] for i in range(1,6)}==set(LANES)
    assert active('2026-12-21-2',datetime(2026,12,21,17,59,tzinfo=LONDON))
    channel='UC0FOZ86bR7OBY23XxuI95ww'
    video='abcdefghijk'
    shot=b'0000ftyp'+bytes(110000)
    day='2026-12-22-4'
    title='What makes a shadow look blue?'
    sn=dict(channelId=channel,title=title,categoryId='27',description='My Diary • '+day)
    def mock(url,data=None,headers=None):
        if 'token' in url:return {'access_token':'fake'}
        if '/channels?' in url:
            return {'items':[dict(id='wrong' if test=='channel' else channel,snippet={'customUrl':'@mydiary9184'},contentDetails={'relatedPlaylists':{'uploads':'list'}})]}
        if '/playlistItems?' in url:
            items=[dict(snippet=sn,contentDetails={'videoId':video})] if test=='duplicate' else []
            if test in ('cap','below_cap'):
                cap=daily_limit(datetime.fromisoformat(day[:10]).date())
                items=[dict(snippet=dict(title='other',description='',publishedAt=day[:10]+'T12:10:00Z'),contentDetails={})]*(cap if test=='cap' else cap-1)
            if test=='title':items=[dict(snippet=dict(title=title,description=''),contentDetails={})]
            return {'items':items}
        if '/upload/' in url:
            calls.append(1)
            assert ('notifySubscribers='+('false' if day.endswith(('-4','-5')) else 'true')) in url and b'"privacyStatus": "public"' in data and b'"tags":' in data
            return {'id':video}
        return {'items':[dict(snippet=sn,status=dict(uploadStatus='processed',privacyStatus='public'))]}
    cwd=os.getcwd()
    with tempfile.TemporaryDirectory() as root,patch.dict(os.environ,{'DIARY_OAUTH':json.dumps(dict(client_id='x',client_secret='x',refresh_token='x')),'SLOT':day,'GITHUB_STEP_SUMMARY':''}),patch.object(publish,'send',mock):
        try:
            os.chdir(root)
            Path('release').mkdir()
            Path('release/short.mp4').write_bytes(shot)
            m=Path('release/meta.json')
            for day in ('2026-12-22-4','2026-12-22-5','2026-12-23-5','2026-12-28-2','2026-12-28-3','2026-12-30-2'):
                os.environ['SLOT']=day
                sn['description']='My Diary • '+day
                meta=dict(day=day,title=title,tags=['shadow','light'],description='Example',duration=26 if day=='2026-12-22-5' else 55,sources=['https://a.example/','https://b.example/'],file='mydiary-'+day+'.mp4',sha256=hashlib.sha256(shot).hexdigest(),**plan(day))
                if block_only(datetime.fromisoformat(day[:10]).date(),plan(day)['hour']):
                    meta.update(engine='v2',views=['block3d']*18)
                    for bad in ({'views':['style']*18},{'views':['block3d']*17+['studio']},{'engine':'v1'}):
                        m.write_text(json.dumps(dict(meta,**bad)))
                        with patch.object(publish,'active',return_value=True),patch.object(publish,'send',side_effect=AssertionError):
                            try:publish.run()
                            except SystemExit as e:assert str(e)=='New releases require native block3d throughout'
                            else:raise AssertionError('Non-block release allowed')
                low,high=duration_limits(day)
                for seconds in (low-.01,high+.01):
                    m.write_text(json.dumps(dict(meta,duration=seconds)))
                    with patch.object(publish,'active',return_value=True),patch.object(publish,'send',side_effect=AssertionError):
                        try:publish.run()
                        except SystemExit as e:assert str(e)=='Wrong date or duration'
                        else:raise AssertionError('Out-of-range release allowed')
                m.write_text(json.dumps(meta))
                from audio_gate import required, CHECKS, MODEL, VERSION
                if required(day):
                    os.environ['REVIEW_DIGEST']=hashlib.sha256(m.read_bytes()).hexdigest()
                    proof_file=m.parent/'audio_review.json'
                    with patch.object(publish,'active',return_value=True),patch.object(publish,'send',side_effect=AssertionError):
                        try:publish.run()
                        except ValueError as e:assert str(e)=='Missing audio-review evidence'
                        else:raise AssertionError('Upload allowed without audio proof')
                    proof=dict(version=VERSION,status='passed',model=MODEL,day=day,
                               master_sha256=meta['sha256'],meta_sha256=os.environ['REVIEW_DIGEST'],
                               asr_wer=.02,audio_wer=.05,checks=dict.fromkeys(CHECKS,True))
                    proof_file.write_text(json.dumps(proof))
                for test,why in [('normal',None),('below_cap',None),('duplicate',None),('channel','Channel ID mismatch'),('title','Duplicate title'),('cap','Daily limit reached'),('stale','Outside London slot'),('digest','Review mismatch')]:
                    calls=[]
                    os.environ['REVIEW_DIGEST']='bad' if test=='digest' else hashlib.sha256(m.read_bytes()).hexdigest()
                    with patch.object(publish,'active',return_value=test!='stale'):
                        try:
                            with patch("builtins.print"):publish.run()
                        except SystemExit as e:assert str(e)==why,(str(e),why)
                        else:assert why is None
                    assert len(calls)==int(test in ('normal','below_cap'))
        finally:os.chdir(cwd)
    print('Passed historical slot rotation, current two-slot cap, timing and mocked upload tests')
if __name__=='__main__':tests()

def benchmarks():
    from measure import summary,update
    now=datetime(2027,1,12,12,34,tzinfo=LONDON)
    rows={}
    for n in range(1,5):
        for i in range(1,5):
            key=f'{START+timedelta(days=n)}-{i}'
            rows[key]={**plan(key),'h168':[168,200 if plan(key)['style']=='paper' else 123]}
    assert summary(rows)['replicate'] is None
    for n in range(1,5):
        bonus=f'{START+timedelta(days=n)}-5'
        rows[bonus]={**plan(bonus),'h168':[168,9000]}
    assert summary(rows)['h168']['block3d']['n']==4
    assert summary(rows)['replicate'] is None
    for i in (2,3):
        key=f'2026-12-28-{i}'
        rows[key]={**plan(key),'h168':[168,321]}
    assert summary(rows)['block3d_cohorts']['all_slots']['h168']['n']==2
    assert summary(rows)['block3d_cohorts']['legacy_bonus']['h168']['n']==4
    assert summary(rows)['replicate'] is None
    del rows[key]
    assert summary(rows)['replicate'] is None
    rows=update({},[('pilot',now-timedelta(hours=23),100)],now)
    assert rows['pilot']['h24']==[23,100]
    rows=update(rows,[('pilot',now-timedelta(hours=24.2),124)],now)
    assert rows['pilot']['h24']==[24.2,124]
    assert summary(rows)['replicate'] is None
    assert not update(rows,[],now)
    print('Passed benchmark guards and snapshot tests')
if __name__=='__main__':benchmarks()
