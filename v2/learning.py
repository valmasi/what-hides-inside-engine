"""Private, offline reach comparison. No account, network, logs or repository writes."""
from statistics import median
from datetime import date
from pathlib import Path
import json,sys,re,math

def compare(rows,now):
    # Callers supply a preserved, deduplicated history in London slot order.
    groups={}
    qualified=[]
    seen=set()
    for r in rows:
        key=r['key']
        if key in seen:raise ValueError('Resolve duplicate observations before analysis')
        seen.add(key)
        if r.get('excluded') or r.get('pilot') or r.get('channel')!='UC0FOZ86bR7OBY23XxuI95ww':continue
        if r.get('published') is not True or not r.get('style'):continue
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}-[1-5]',key):raise ValueError('Malformed key')
        d=date.fromisoformat(key[:10])
        if d>now:raise ValueError('Future key')
        slot=int(key[-1])
        if slot not in (1,2,3,4,5) or (slot==5)!=(r['style']=='block3d'):raise ValueError('Wrong slot or format')
        g=groups.setdefault((r['style'],r.get('duration_band'),slot),{24:[],168:[]})
        for h in [24,168]:
            sample=r.get('h'+str(h))
            if not sample:continue
            age,views=sample
            if age is None or views is None or not math.isfinite(age) or abs(age-h)>2:continue
            if type(views)!=int or views<0:raise ValueError('Bad public count')
            g[h].append(views)
            if h==168:qualified.append(((d,[1,2,5,3,4].index(slot)),views))
    ordered=[v for _,v in sorted(qualified)]
    base=median(ordered[:28]) if len(ordered)>=28 else None
    recent=median(ordered[-28:]) if len(ordered)>=56 else None
    return dict(eligible=len(ordered),baseline=base,latest=recent,
                ratio=recent/base if base and recent is not None else None,
                groups={str(k):{h:(len(v),median(v) if v else None) for h,v in g.items()} for k,g in groups.items()})

if __name__=='__main__':
    report=json.loads(Path(sys.argv[1]).read_text())
    print(json.dumps(compare(report['rows'],date.fromisoformat(report['as_of'])),indent=2))
