"""Data-only research and release contract. No credentials, API calls or generated code."""
import datetime as dt
import json, re, hashlib
from urllib.parse import urlsplit
from pathlib import Path
from zoneinfo import ZoneInfo

LONDON = ZoneInfo("Europe/London")
CHANNEL = "UCLLFxMaO_pVn4japr7nG37A"
WEIGHTS = (5, 4, 4, 3, 2, 2)  # opening, stakes, visual proof, momentum, novelty, demand
BASE = Path("private/records/investigations")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def url(link):
    p = urlsplit(link)
    require(p.scheme == 'https' and p.hostname and '.' in p.hostname and not p.username and not re.search(r'[\s<>]',link), 'source URL')
    return p.hostname.removeprefix('www.')


def plain(s, minimum=1, maximum=480):
    require(isinstance(s,str) and minimum <= len(s.strip()) <= maximum and not re.search(r'[<>\x00-\x1f{}\\]',s),'invalid or missing text')


def check_date(date, day):
    require(dt.date(1995,1,1) <= dt.date.fromisoformat(date) <= day, 'date outside 1995 to today')


def rank(candidates, day):
    require(len(candidates)==3 and len({c['slug'] for c in candidates})==3, 'need three distinct topics')
    results=[]
    for c in candidates:
        require(re.fullmatch('[a-z0-9-]{4,70}', c['slug']), 'slug')
        require(type(c['year']) is int and 1995<=c['year']<=day.year,'story year')
        plain(c['question'],15,140)
        plain(c['case'],45)
        url(c['lead'])
        check_date(c['date'],day)
        scores=c['scores']
        require(len(scores)==6 and all(type(v) is int and 0<=v<=5 for v in scores),'six integer scores')
        results.append((sum(a*b for a,b in zip(scores, WEIGHTS)),scores[2],scores[1],c['slug']))
    return sorted(results,reverse=True)


def validate(d,day,previous=()):
    require(d['day']==day.isoformat(),'wrong day')
    best=rank(d['candidates'],day)[0]
    require(best[0]>=72 and best[3]==d['winner'],'winner mismatch or weak story')
    require(not set(previous).intersection(c['slug'] for c in d['candidates']),'repeat topic')
    for key in ['decision','countercheck','limits','answer','impact']:
        plain(d[key],24)
    plain(d['title'],18,85)
    require(len(d['tags']) in range(3,9),'tags')
    for t in d['tags']: plain(t,2,36)
    sources=d['sources']
    require(4<=len(sources)<=9, 'source count')
    domains=set()
    for k,s in sources.items():
        check_date(s['date'],day)
        plain(s['title'],8,120)
        plain(s['publisher'],2,55)
        plain(s['locator'],8)
        domains.add(url(s['url']))
        require(s['kind'] in ['primary','reporting','academic','analysis'],'source type')
    require(len(domains)>=3 and len({s['publisher'] for s in sources.values()})>=3 and
            len({s['url'] for s in sources.values()})==len(sources),'source independence')
    require({'primary','reporting'} <= {s['kind'] for s in sources.values()},'primary and independent journalism needed')
    claims=d['claims']
    require(len(claims)>=5,'thin evidence')
    for k,c in claims.items():
        plain(c['fact'],15)
        require(c['verdict'] in ['supported','qualified'] and c['evidence'],'unsupported')
        for key,note in c['evidence'].items():
            require(key in sources,'source reference')
            plain(note,12)
        if c['central']:
            require(len({sources[i]['publisher'] for i in c['evidence']})>=2,'central claim corroboration')
    require(sum(c['central'] is True for c in claims.values())>=2,'two core claims')
    beats=d['beats']
    require(13<=len(beats)<=17 and 155<=sum(len(b['line'].split()) for b in beats)<=207,'duration or word count')
    require(beats[0]['line'].endswith('?') and beats[1]['line']==d['answer'] and beats[-1]['line']==d['impact'],'hook, answer or consequence')
    used=set()
    for b in beats:
        plain(b['line'],10,145)
        plain(b['label'],2,34)
        require(b['claims'] and set(b['claims'])<=set(claims),'unmapped narration')
        used.update(b['claims'])
        require(b['set'] in d['sets'] and len(b['views'])==2,'two camera positions')
        for view in b['views']:
            require(len(view)==7 and all(type(v) in [float,int] and abs(v)<1000 for v in view) and 12<=view[6]<=110,'camera')
    require(used==set(claims) and set(sources)=={i for c in claims.values() for i in c['evidence']},'unused sources or claims')
    require(len({b['set'] for b in beats})>=5 and len({tuple(v) for b in beats for v in b['views']})>=len(beats)*2-2,'repeated compositions')
    require(len(json.dumps(d))<180000,'oversize edition')
    return best


def approved(d,review):
    require(review['digest']==digest(d),'review mismatch')
    require(all(review[k] is True for k in ('source_dates','independence','rights','fairness','accuracy','visuals','no_unresolved_issues')),'review failed')
    require(set(review['checks'])==set(d['claims']),'incomplete audit')
    for s in review['checks'].values(): plain(s,15)
    plain(review['visual_note'],30)
    plain(review['challenge'],30)


def schedule(day):
    return dt.datetime.combine(day,dt.time(19),tzinfo=LONDON).astimezone(dt.timezone.utc)


def description(d):
    refs='\n'.join(f"{s['publisher']} ({s['date']}) • {s['title']}\n{s['url']}" for s in d['sources'].values())
    text=f"{d['answer']} {d['impact']}\n\n{d['limits']}\n\nOriginal 3D reconstruction with synthetic narration. Illustrations are schematic.\n\nSources\n{refs}\n\n#WhatHidesInside #Geopolitics #Shorts"
    require(len(text.encode())<4900,'description overflow')
    return text


if __name__=='__main__':
    import sys
    d=json.loads(Path(sys.argv[1]).read_text())
    day=dt.date.fromisoformat(d['day'])
    print(validate(d,day),digest(d))
    description(d)
    if len(sys.argv)>2: approved(d,json.loads(Path(sys.argv[2]).read_text()))
