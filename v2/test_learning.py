from datetime import date,timedelta
from learning import compare
start=date(2026,12,23)
data=[dict(key=str(start+timedelta(days=k))+'-1',channel='UC0FOZ86bR7OBY23XxuI95ww',
           published=True,style='blueprint',duration_band='50-59',h168=[166,10 if k<28 else 30])
      for k in range(56)]
end=start+timedelta(days=56)
assert compare(data[:27],end)['baseline'] is None
assert compare(data[:55],end)['ratio'] is None
assert compare(data[::-1],end)['ratio']==3
assert compare(data+[dict(data[0],key=str(end)+'-5',style='block3d',excluded=True)],end)['eligible']==56
assert compare([dict(d,h168=[171,50]) for d in data],end)['eligible']==0
assert compare([dict(d,h168=[168,0]) for d in data],end)['ratio'] is None
assert compare([dict(d,h168=None) for d in data],end)['baseline'] is None
assert compare([dict(d,channel='wrong') for d in data],end)['eligible']==0
print('Private comparison fixtures passed')
