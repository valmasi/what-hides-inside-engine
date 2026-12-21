import sys,os,tempfile,hashlib,json
from datetime import datetime,timedelta
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import active,plan,START,LONDON,STYLES,HOURS,LANES
import publish
def tests():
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
    for key in ['2026-12-21-1','2026-12-25','2026-12-26-5','2026-12-20-2']:
        try:plan(key)
        except ValueError:pass
        else:raise AssertionError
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
            if test=='cap':items=[dict(snippet=dict(title='other',description='',publishedAt='2026-12-22T12:10:00Z'),contentDetails={})]*4
            if test=='title':items=[dict(snippet=dict(title=title,description=''),contentDetails={})]
            return {'items':items}
        if '/upload/' in url:
            calls.append(1)
            assert 'notifySubscribers=false' in url and b'"privacyStatus": "public"' in data and b'"tags":' in data
            return {'id':video}
        return {'items':[dict(snippet=sn,status=dict(uploadStatus='processed',privacyStatus='public'))]}
    cwd=os.getcwd()
    with tempfile.TemporaryDirectory() as root,patch.dict(os.environ,{'DIARY_OAUTH':json.dumps(dict(client_id='x',client_secret='x',refresh_token='x')),'SLOT':day,'GITHUB_STEP_SUMMARY':''}),patch.object(publish,'send',mock):
        try:
            os.chdir(root)
            Path('release').mkdir()
            Path('release/short.mp4').write_bytes(shot)
            m=Path('release/meta.json')
            meta=dict(day=day,title=title,tags=['shadow','light'],description='Example',duration=26,sources=['https://a.example/','https://b.example/'],file='mydiary-'+day+'.mp4',sha256=hashlib.sha256(shot).hexdigest(),**plan(day))
            m.write_text(json.dumps(meta))
            for test,why in [('normal',None),('duplicate',None),('channel','Channel ID mismatch'),('title','Duplicate title'),('cap','Daily limit reached'),('stale','Outside London slot'),('digest','Review mismatch')]:
                calls=[]
                os.environ['REVIEW_DIGEST']='bad' if test=='digest' else hashlib.sha256(m.read_bytes()).hexdigest()
                with patch.object(publish,'active',return_value=test!='stale'):
                    try:
                        with patch("builtins.print"):publish.run()
                    except SystemExit as e:assert str(e)==why,(str(e),why)
                    else:assert why is None
                assert len(calls)==int(test=='normal')
        finally:os.chdir(cwd)
    print('Passed four-slot rotation, timing and mocked upload tests')
if __name__=='__main__':tests()

def benchmarks():
    from measure import summary,update
    now=datetime(2027,1,12,12,34,tzinfo=LONDON)
    rows={}
    for n in range(4,12):
        for i in range(1,5):
            key=f'{START+timedelta(days=n)}-{i}'
            rows[key]={**plan(key),'h168':[168,200 if plan(key)['style']=='paper' else 123]}
    assert summary(rows)['replicate']=='paper'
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
