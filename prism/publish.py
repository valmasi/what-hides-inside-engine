"""Upload one verified master. Treat both release files as data only."""
import hashlib,os, json, re, time, secrets
from datetime import date,datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib import request, parse, error

import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import active, plan, LONDON, daily_limit, duration_limits, block_only

BASE='https://www.googleapis.com/youtube/v3/'
def send(url,data=None,headers=None):
    try:
        with request.urlopen(request.Request(url,data,headers or {}),timeout=100) as r:
            return json.load(r)
    except error.HTTPError as e:
        try:
            body=json.load(e)['error']
            reason=body if isinstance(body,str) else body['errors'][0]['reason']
        except Exception:
            reason='unknown'
        reason=re.sub('[^a-zA-Z0-9_-]','',str(reason))[:60]
        raise SystemExit(f'Google HTTP {e.code} ({reason}). Check Studio before retrying.') from None

def check(ok,why):
    if not ok: raise SystemExit(why)
def run():
    day=os.environ['SLOT']
    check(active(day),'Outside London slot')
    spec=plan(day)
    f=Path('release/short.mp4')
    m=Path('release/meta.json')
    check(not m.is_symlink() and not f.is_symlink() and m.stat().st_size<20000 and 100000<f.stat().st_size<120000000,'Invalid release')
    meta=json.loads(m.read_text())
    low,high=duration_limits(day)
    check(meta['day']==day and low<=meta['duration']<=high,'Wrong date or duration')
    check((meta['style'],meta['lane'])==(spec['style'],spec['lane']),'Wrong experiment')
    if block_only(date.fromisoformat(day[:10]),spec['hour']):
        views=meta.get('views')
        check(meta.get('engine')=='v2' and isinstance(views,list) and 15<=len(views)<=22
              and all(v=='block3d' for v in views),'New releases require native block3d throughout')
    tags=meta['tags']
    check(isinstance(tags,list) and 2<=len(tags)<=5 and all(isinstance(t,str) and 2<=len(t)<=42 and not set('<>#,')&set(t) for t in tags),'Invalid tags')
    title=meta['title']
    sources=meta['sources']
    check(len({parse.urlsplit(u).hostname for u in sources if u.startswith('https://')})>=2,'Need two sources')
    stamp='My Diary • '+day
    check(meta.get('file')=='mydiary-'+day+'.mp4','Wrong master or calibration')
    check(meta.get('sha256')==hashlib.sha256(f.read_bytes()).hexdigest(),'Master mismatch')
    check(hashlib.sha256(m.read_bytes()).hexdigest()==os.environ['REVIEW_DIGEST'],'Review mismatch')
    from audio_gate import verify as verify_audio
    verify_audio(m.parent,day)
    desc=meta['description']+'\n\nFurther reading\n'+'\n'.join(sources)+'\n\n'+stamp+'   #Shorts'
    check(18<=len(title)<=68 and '?' in title and '#' not in title and len(desc.encode())<4900 and not re.search('[<>]',title+desc),'Invalid metadata')
    clip=f.read_bytes()
    check(clip[4:8]==b'ftyp','Invalid MP4')
    check(bool(os.getenv('DIARY_OAUTH')),'My Diary authorisation needed. No upload attempted.')
    params=json.loads(os.environ['DIARY_OAUTH'])
    check(set(params)=={'client_id','client_secret','refresh_token'},'Invalid authorisation')
    token=send('https://oauth2.googleapis.com/token',parse.urlencode(dict(params,grant_type='refresh_token')).encode())['access_token']
    auth={'Authorization':'Bearer '+token}
    def get(resource,**query):
        return send(BASE+resource+'?'+parse.urlencode(query),headers=auth)['items']
    mine=get('channels',part='id,snippet,contentDetails',mine='true')
    check(len(mine)==1 and mine[0]['id']=='UC0FOZ86bR7OBY23XxuI95ww','Channel ID mismatch')
    channel=mine[0]
    if channel['snippet'].get('customUrl','').lower()!='@mydiary9184':
        match=get('channels',part='id',forHandle='@mydiary9184')
        check(len(match)==1 and match[0]['id']==channel['id'],'Handle mismatch')
    print('Verified @mydiary9184',flush=True)
    uploads=channel['contentDetails']['relatedPlaylists']['uploads']
    recent=get('playlistItems',part='snippet,contentDetails',playlistId=uploads,maxResults=50)
    vid=None
    count=0
    for item in recent:
        sn=item['snippet']
        when=item['contentDetails'].get('videoPublishedAt',sn.get('publishedAt'))
        if when and datetime.fromisoformat(when).astimezone(LONDON).date().isoformat()==day[:10]:
            count+=1
        if stamp in sn['description']:
            vid=item['contentDetails']['videoId']
            print('Already uploaded. Skipping insert.')
            break
        check(sn['title'].strip().casefold()!=title.strip().casefold(),'Duplicate title')
    if not vid:
        check(count<daily_limit(date.fromisoformat(day[:10])),'Daily limit reached')
        check(active(day),'London slot closed')
        info={'snippet':dict(title=title,description=desc,tags=tags,categoryId='27',defaultLanguage='en-GB',defaultAudioLanguage='en-GB'),
              'status':dict(privacyStatus='public',selfDeclaredMadeForKids=False,containsSyntheticMedia=True)}
        boundary=secrets.token_hex(20)
        mark=b'--'+boundary.encode()
        body=b'\r\n'.join([mark,b'Content-Type: application/json; charset=UTF-8',b'',json.dumps(info).encode(),mark,b'Content-Type: video/mp4',b'',clip,mark+b'--',b''])
        response=send('https://www.googleapis.com/upload/youtube/v3/videos?part=snippet,status&uploadType=multipart&notifySubscribers='+('false' if day.endswith(('-4','-5')) else 'true'),body,
                      {**auth,'Content-Type':'multipart/related; boundary='+boundary})
        vid=response['id']
    check(re.fullmatch('[a-zA-Z0-9_-]{11}',vid),'Invalid video ID')
    url='https://www.youtube.com/shorts/'+vid
    print('Studio record',url,flush=True)
    for i in range(18):
        videos=get('videos',part='snippet,status',id=vid)
        if videos:
            check(videos[0]['snippet']['channelId']==channel['id'],'Wrong channel')
            status=videos[0]['status']
            state=status['uploadStatus']
            print('YouTube',state,status['privacyStatus'],flush=True)
            check(state not in ('rejected','failed','deleted'),'Check Studio for processing issue')
            if state=='processed':
                check(status['privacyStatus']=='public','Video is not public. Check Studio.')
                sn=videos[0]['snippet']
                check(stamp in sn['description'] and sn['title']==title and sn['categoryId']=='27','Check Studio metadata')
                print('Verified public',url)
                if os.getenv('GITHUB_STEP_SUMMARY'):
                    with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as report:
                        report.write(f'[View the published Short]({url})\n')
                return
        time.sleep(10)
    raise SystemExit('Processing still pending. Check Studio before retrying.')
if __name__=='__main__':run()

