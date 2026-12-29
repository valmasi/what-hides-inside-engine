"""One date, one durable reservation, one private upload. Changes to a reviewed edition invalidate it."""
import datetime as dt
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
from .rules import BASE,CHANNEL,LONDON,require,validate,approved,digest,description,schedule

WORK=Path("build/investigation")
HISTORY=Path("private/records/trends/covered.json")
NOW=lambda: dt.datetime.now(LONDON)

def git(*args,repo="private"):
    return subprocess.check_output(["git","-C",repo,*args],text=True,stderr=subprocess.DEVNULL).strip()

def record(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2))
    git("add","--",str(path.relative_to('private')))
    git("commit","-qm","Investigation "+path.stem+" "+data['state'])
    git("push","-q","origin","HEAD:main")

def read(path):
    return json.loads(path.read_text())

def policy(day):
    import yaml
    cfg=yaml.safe_load(Path("private/config/studio.yml").read_text())
    sw=cfg['switches']
    require(sw['pause'] is False and all(sw[k] is True for k in ['publish_enabled','recurring_production','trend_daily']) and
            cfg['approvals']['trend_auto_publish'] is True and cfg['channels']['primary']['channel_id']==CHANNEL,'studio hold')
    require(not any(Path(x).exists() for x in ('PAUSE','dispatch/PAUSE','private/PAUSE','private/records/investigations/PAUSE')),'paused')
    require(NOW().date()==day and schedule(day)>NOW()+dt.timedelta(minutes=12),'stale release')
    require(not any(x.get('date')==day.isoformat() and x.get('video_id') for x in read(HISTORY)),'legacy release')

def channel(yt,day,title,ignore=None):
    channels=yt.channels().list(part='snippet,contentDetails',mine=True).execute()['items']
    require(len(channels)==1 and channels[0]['id']==CHANNEL and
       channels[0]['snippet'].get('customUrl','').lower()=='@whathidesinside','channel mismatch')
    playlist=channels[0]['contentDetails']['relatedPlaylists']['uploads']
    items=yt.playlistItems().list(playlistId=playlist,part='contentDetails',maxResults=50).execute()['items']
    ids=[i['contentDetails']['videoId'] for i in items if i['contentDetails']['videoId']!=ignore]
    require(ids,'cannot verify channel history')
    found=yt.videos().list(part='snippet,status',id=','.join(ids)).execute()['items']
    require(len(found)==len(ids),'ambiguous upload history')
    for item in found:
        require(item['snippet']['channelId']==CHANNEL,'unexpected channel')
        status=item['status']
        require(item['snippet']['title'].casefold()!=title.casefold(),'existing title')
        t=status.get('publishAt') or item['snippet']['publishedAt']
        require(dt.datetime.fromisoformat(t).astimezone(LONDON).date()!=day,'channel day occupied')

def ready(day):
    policy(day)
    fn=day.isoformat()+'.json'
    story=BASE/'editions'/fn
    signoff=BASE/'reviews'/fn
    lock=BASE/'releases'/fn
    if lock.exists():
        state=read(lock)
        require(state['state'] in ('scheduled','public'),'unresolved reservation, inspect privately')
        print('Date already reserved and delivered')
        return
    if not story.exists() or not signoff.exists():
        print('HOLD: waiting for a dated edition and review')
        return
    prior=[]
    for p in (BASE/'releases').glob('*.json'):
        old=read(p)
        require(old['state'] in ('scheduled','public'),'unresolved earlier reservation')
        if 0<(day-dt.date.fromisoformat(p.stem)).days<=90:prior.append(old['slug'])
    d=read(story)
    validate(d,day,prior)
    approved(d,read(signoff))
    description(d)
    return d,lock

def live_code():
    require(not Path('PAUSE').exists() and not Path('dispatch/PAUSE').exists(),'paused')
    # Public refs are read without credentials. A concurrent My Diary change is harmless.
    git('fetch','-q','--depth=1','origin','main',repo='.')
    require(not git('diff','--name-only','HEAD','FETCH_HEAD','--','dispatch','PAUSE','.github/workflows/daily-trend.yml',repo='.'),'release code changed')

def run(mode):
    from trend.youtube import _client
    require(os.environ.get('GITHUB_REPOSITORY')=='valmasi/what-hides-inside-engine' and os.environ.get('GITHUB_REF')=='refs/heads/main','workflow only')
    require(os.environ.get('YT_CHANNEL_ID')==CHANNEL,'channel binding')
    day=NOW().date()
    if mode=='publish':
        git('pull','--ff-only','-q','origin','main')
        live_code()
    edition=ready(day)
    if not edition:return
    d,lock=edition
    yt=_client()
    channel(yt,day,d['title'])
    if mode=='check':
        WORK.mkdir(parents=True,exist_ok=True)
        (WORK/'today.json').write_text(json.dumps(d))
        with open(os.environ['GITHUB_OUTPUT'],'a') as f: print('ready=yes',file=f)
        print('Identity, evidence, review and slot passed')
        return
    require(mode=='publish','unknown mode')
    qa=read(WORK/'qa.json')
    master=WORK/'master.mp4'
    require(qa['digest']==digest(d) and qa['video']==hashlib.sha256(master.read_bytes()).hexdigest(),'changed master')
    state=dict(state='reserved',slug=d['winner'],qa=qa,run=os.environ['GITHUB_RUN_ID'],scheduled=schedule(day).isoformat())
    record(lock,state)
    from googleapiclient.http import MediaFileUpload
    status=dict(privacyStatus='private',selfDeclaredMadeForKids=False,containsSyntheticMedia=True)
    snippet=dict(title=d['title'],description=description(d),tags=d['tags'],categoryId='27',defaultLanguage='en-GB',defaultAudioLanguage='en-GB')
    result=yt.videos().insert(part='snippet,status',body={'snippet':snippet,'status':status},
        media_body=MediaFileUpload(str(master),chunksize=8<<20,resumable=True),notifySubscribers=True).execute(num_retries=0)
    vid=result['id']
    state.update(state='private',video_id=vid)
    record(lock,state)
    for _ in range(60):
        video=yt.videos().list(part='snippet,status',id=vid).execute()['items'][0]
        require(video['snippet']['channelId']==CHANNEL and video['status']['privacyStatus']=='private','private upload verification')
        phase=video['status']['uploadStatus']
        if phase=='processed':break
        require(phase=='uploaded','processing failure')
        time.sleep(10)
    else: raise ValueError('processing timeout')
    git('pull','--ff-only','-q','origin','main')
    policy(day)
    live_code()
    fn=day.isoformat()+'.json'
    require(read(lock)==state and digest(read(BASE/'editions'/fn))==qa['digest'],'edition changed')
    approved(d,read(BASE/'reviews'/fn))
    channel(yt,day,d['title'],vid)
    status['publishAt']=schedule(day).isoformat().replace('+00:00','Z')
    result=yt.videos().update(part='status',body={'id':vid,'status':status}).execute()
    require(result['status']['privacyStatus']=='private' and dt.datetime.fromisoformat(result['status']['publishAt'])==schedule(day),'schedule unconfirmed')
    state.update(state='scheduled')
    record(lock,state)
    print('Verified scheduled release at 19:00 London')

if __name__=='__main__':
    try: run(sys.argv[1])
    except Exception as error:
        code=getattr(getattr(error,'resp',None),'status',None)
        # Keep URLs, access details, scripts and upload sessions out of the public log.
        reason=str(error) if type(error) is ValueError and len(str(error))<64 else type(error).__name__
        sys.exit(f'HOLD {reason} {code or ""}')
