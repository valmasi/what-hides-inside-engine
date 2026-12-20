"""Upload one verified master. Treat both release files as data only."""
import os, json, re, time, secrets
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib import request, parse, error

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
    day=datetime.now(ZoneInfo('Europe/London')).date().isoformat()
    f=Path('release/short.mp4')
    m=Path('release/meta.json')
    check(not m.is_symlink() and not f.is_symlink() and m.stat().st_size<20000 and 100000<f.stat().st_size<120000000,'Invalid release')
    meta=json.loads(m.read_text())
    check(meta['day']==day and 21<=meta['duration']<=47,'Wrong date or duration')
    title=meta['title']
    sources=meta['sources']
    check(len({parse.urlsplit(u).hostname for u in sources if u.startswith('https://')})>=2,'Need two sources')
    # The user requested a separate explanatory edition of the pilot alongside the puzzle.
    explainer=(day=='2026-12-20' and title=='Why does this circle roll if every dot moves in a straight line?')
    stamp='Prism / '+day+(' / Explained' if explainer else '')
    desc=meta['description']+'\n\nFurther reading\n'+'\n'.join(sources)+'\n\n'+stamp+'   #Shorts'
    check(18<=len(title)<=85 and len(desc.encode())<4900 and not re.search('[<>]',title+desc),'Invalid metadata')
    clip=f.read_bytes()
    check(clip[4:8]==b'ftyp','Invalid MP4')
    params={k:os.environ['YT_'+k.upper()] for k in ['client_id','client_secret','refresh_token']}
    token=send('https://oauth2.googleapis.com/token',parse.urlencode(dict(params,grant_type='refresh_token')).encode())['access_token']
    auth={'Authorization':'Bearer '+token}
    def get(resource,**query):
        return send(BASE+resource+'?'+parse.urlencode(query),headers=auth)['items']
    mine=get('channels',part='id,snippet,contentDetails',mine='true')
    check(len(mine)==1 and mine[0]['id']==os.environ['YT_CHANNEL_ID'],'Channel ID mismatch')
    channel=mine[0]
    if channel['snippet'].get('customUrl','').lower()!='@whathidesinside':
        match=get('channels',part='id',forHandle='@WhatHidesInside')
        check(len(match)==1 and match[0]['id']==channel['id'],'Handle mismatch')
    print('Verified @WhatHidesInside',flush=True)
    uploads=channel['contentDetails']['relatedPlaylists']['uploads']
    recent=get('playlistItems',part='snippet,contentDetails',playlistId=uploads,maxResults=50)
    vid=None
    for item in recent:
        sn=item['snippet']
        if stamp in sn['description'] or sn['title'].strip().casefold()==title.strip().casefold():
            vid=item['contentDetails']['videoId']
            print('Already uploaded. Skipping insert.')
            break
    if not vid:
        info={'snippet':dict(title=title,description=desc,categoryId='27',defaultLanguage='en-GB',defaultAudioLanguage='en-GB'),
              'status':dict(privacyStatus='public',selfDeclaredMadeForKids=False,containsSyntheticMedia=True)}
        boundary=secrets.token_hex(20)
        mark=b'--'+boundary.encode()
        body=b'\r\n'.join([mark,b'Content-Type: application/json; charset=UTF-8',b'',json.dumps(info).encode(),mark,b'Content-Type: video/mp4',b'',clip,mark+b'--',b''])
        response=send('https://www.googleapis.com/upload/youtube/v3/videos?part=snippet,status&uploadType=multipart',body,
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
                print('Verified public',url)
                if explainer:
                    original=get('videos',part='snippet,status',id='ZatDMIgZM6k')
                    check(vid!='ZatDMIgZM6k' and original and original[0]['snippet']['channelId']==channel['id']
                          and original[0]['status']['privacyStatus']=='public','Check original visibility in Studio')
                    print('Original still public https://www.youtube.com/shorts/ZatDMIgZM6k')
                if os.getenv('GITHUB_STEP_SUMMARY'):
                    with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as report:
                        report.write(f'[View the published Short]({url})\n')
                return
        time.sleep(10)
    raise SystemExit('Processing still pending. Check Studio before retrying.')
if __name__=='__main__':run()
