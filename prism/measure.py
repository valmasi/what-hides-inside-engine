"""Only public view counts from this series leave memory. No tokens or Studio data in output."""
import json,os,re,sys
from datetime import datetime,timezone,timedelta
from pathlib import Path
from statistics import median
from urllib import request,parse
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import plan,STYLES,LONDON,BLOCK_STYLE,block_only
CHANNEL='UC0FOZ86bR7OBY23XxuI95ww'
def get_public():
    cred=json.loads(os.environ['DIARY_OAUTH'])
    raw=parse.urlencode(dict(cred,grant_type='refresh_token')).encode()
    with request.urlopen('https://oauth2.googleapis.com/token',raw,timeout=30) as f:
        token=json.load(f)['access_token']
    def get(name,**params):
        url='https://www.googleapis.com/youtube/v3/'+name+'?'+parse.urlencode(params)
        with request.urlopen(request.Request(url,headers={'Authorization':'Bearer '+token}),timeout=30) as f:
            return json.load(f)
    mine=get('channels',mine='true',part='id,snippet,contentDetails')['items']
    if len(mine)!=1 or mine[0]['id']!=CHANNEL or mine[0]['snippet'].get('customUrl','').lower()!='@mydiary9184':
        raise ValueError('Wrong channel')
    playlist=mine[0]['contentDetails']['relatedPlaylists']['uploads']
    cursor={}
    for _ in range(3):
        r=get('playlistItems',playlistId=playlist,part='contentDetails',maxResults=50,**cursor)
        ids=','.join(i['contentDetails']['videoId'] for i in r['items'])
        if not ids:break
        for v in get('videos',id=ids,part='snippet,statistics,status')['items']:
            sn=v['snippet']
            if sn['channelId']!=CHANNEL or v['status']['privacyStatus']!='public' or 'viewCount' not in v['statistics']:continue
            m=re.search(r'\nMy Diary • (\d{4}-\d{2}-\d{2}-[1-5])   #Shorts\s*$',sn['description'])
            if v['id']=='JN6GqYkURoY':key='pilot'
            elif m:key=m[1]
            else:continue
            published=datetime.fromisoformat(sn['publishedAt'])
            if key!='pilot' and published.astimezone(LONDON).date().isoformat()!=key[:10]:continue
            yield key,published,int(v['statistics']['viewCount'])
        if not r.get('nextPageToken'):break
        cursor={'pageToken':r['nextPageToken']}
def update(rows,items,now):
    out={}
    for key,at,views in items:
        hours=(now-at).total_seconds()/3600
        if not 0<=hours<28*24:continue
        spec=plan(key) if key!='pilot' else dict(style='pilot',lane='space',hour=0)
        row=dict(**spec,age=round(hours,2),views=views)
        for h in (24,168):
            tag='h'+str(h)
            prev=rows.get(key,{}).get(tag)
            if prev:row[tag]=prev
            if abs(hours-h)<=2 and (not prev or abs(hours-h)<abs(prev[0]-h)):
                row[tag]=[round(hours,2),views]
        out[key]=row
    return out
def summary(rows):
    result={}
    for age in ('h24','h168'):
        stats={}
        for style in (*STYLES,BLOCK_STYLE):
            sample=[v for v in rows.values() if v['style']==style and age in v]
            views=[v[age][1] for v in sample]
            stats[style]=dict(n=len(sample),median_views=median(views) if sample else None,
                              slots=len({v['hour'] for v in sample}),topics=len({v['lane'] for v in sample}))
        result[age]=stats
    # Do not pool the historical fixed afternoon experiment with the new all-slot policy.
    from datetime import date
    cohorts={'legacy_bonus':{},'all_slots':{}}
    for cohort in cohorts:
        for age in ('h24','h168'):
            sample=[v for k,v in rows.items() if k!='pilot' and v['style']==BLOCK_STYLE and age in v
                    and block_only(date.fromisoformat(k[:10]),v['hour'])==(cohort=='all_slots')]
            vals=[v[age][1] for v in sample]
            cohorts[cohort][age]=dict(n=len(sample),median_views=median(vals) if vals else None,
                                      slots=len({v['hour'] for v in sample}),topics=len({v['lane'] for v in sample}))
    result['block3d_cohorts']=cohorts
    # Only use complete historical four-day blocks for style decisions. Each pair of
    # style, subject and time occurs once in each balanced block.
    from plan import START
    from datetime import date
    blocks={}
    for key,row in rows.items():
        if row['style'] not in STYLES or 'h168' not in row:continue
        idx=(date.fromisoformat(key[:10])-START).days//4
        blocks.setdefault(idx,[]).append(row)
    leaders=[]
    for idx,group in sorted(blocks.items()):
        if len(group)!=16:continue
        avg={s:median(r['h168'][1] for r in group if r['style']==s) for s in STYLES}
        a,b,*_=sorted(avg,key=avg.get,reverse=True)
        leaders.append((idx,a if avg[b]>=100 and avg[a]>=avg[b]*1.25 else None))
    result['replicate']=None
    if len(leaders)>=2 and leaders[-1][0]==leaders[-2][0]+1 and leaders[-1][1]==leaders[-2][1]:
        result['replicate']=leaders[-1][1]
    result['balanced_blocks']=len(leaders)
    return result
def main():
    path=Path('previous/snapshot.json')
    rows=json.loads(path.read_text())['rows'] if path.exists() else {}
    now=datetime.now(timezone.utc)
    latest=update(rows,list(get_public()),now)
    report=dict(at=now.isoformat(),rows=latest,comparison=summary(latest))
    Path('snapshot.json').write_text(json.dumps(report,sort_keys=True))
    print('My Diary verified. Series videos:',len(latest),'prior sample:',len(rows),'captured at',now.isoformat())
    print('Public views by slot',json.dumps({k:v['views'] for k,v in sorted(latest.items())[-8:]}))
    print('Benchmark',json.dumps(report['comparison']))
if __name__=='__main__':
    try:main()
    except Exception as exc:sys.exit('Measurement failed: '+type(exc).__name__)
