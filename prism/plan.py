"""London production slots and balanced subject/style assignments."""
import re, sys
from datetime import date,datetime
from zoneinfo import ZoneInfo
LONDON=ZoneInfo('Europe/London')
START=date(2026,12,21)
HOURS=(7,12,18,22)
STYLES=('cinematic','paper','blueprint','print')
LANES=('space','perception','engineering','nature')
def plan(key):
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}-[1-4]',key):raise ValueError('Expected YYYY-MM-DD-N')
    day=date.fromisoformat(key[:10])
    if day<START or key=='2026-12-21-1':raise ValueError('Legacy day or Mars slot')
    i=int(key[-1])-1
    d=(day-START).days%4
    return {'style':STYLES[i^d],'lane':LANES[i^(0,2,3,1)[d]],'hour':HOURS[i]}
def active(key,now=None):
    now=(now or datetime.now(LONDON)).astimezone(LONDON)
    h=plan(key)['hour']
    return key[:10]==now.date().isoformat() and h<=now.hour<next((x for x in HOURS if x>h),24)
if __name__=='__main__':
    print(plan(sys.argv[1]))
