"""London production slots, historical styles and current subject rotation."""
import re, sys
from datetime import date,datetime
from zoneinfo import ZoneInfo
LONDON=ZoneInfo('Europe/London')
START=date(2026,12,21)
# Keep the original four keys stable. The fifth runs between 2 and 3.
HOURS=(7,12,18,22)
BLOCK_START=date(2026,12,22)
BLOCK_HOUR=15
BLOCK_STYLE='block3d'
# Keep previous episode assignments immutable; the next London slot switches format.
BLOCK_ONLY_START=(date(2026,12,27),22)
TWO_SLOT_START=date(2026,12,28)
TWO_SLOT_HOURS=(12,18)

def block_only(day,hour):
    return (day,hour)>=BLOCK_ONLY_START

STYLES=('cinematic','paper','blueprint','print')
LANES=('space','perception','engineering','nature')

def duration_limits(key):
    """Use the actual London window order, including the afternoon bonus."""
    window = (date.fromisoformat(key[:10]), plan(key)['hour'])
    return (50, 59) if window >= (date(2026, 12, 22), 22) else (21, 37)

def daily_limit(day):
    if day>=TWO_SLOT_START:return len(TWO_SLOT_HOURS)
    return len(HOURS)+int(day>=BLOCK_START)

def plan(key):
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}-[1-5]',key):raise ValueError('Expected YYYY-MM-DD-N')
    day=date.fromisoformat(key[:10])
    if day<START or key=='2026-12-21-1':raise ValueError('Legacy day or Mars slot')
    i=int(key[-1])-1
    d=(day-START).days%4
    if i==4:
        if day<BLOCK_START:raise ValueError('Before first 3D slot')
        return dict(style=BLOCK_STYLE,lane=LANES[(day-BLOCK_START).days%4],hour=BLOCK_HOUR)
    return {'style':BLOCK_STYLE if block_only(day,HOURS[i]) else STYLES[i^d],
            'lane':LANES[i^(0,2,3,1)[d]],'hour':HOURS[i]}
def active(key,now=None):
    now=(now or datetime.now(LONDON)).astimezone(LONDON)
    h=plan(key)['hour']
    # Preserve the old boundaries and keys; the disabled windows stay closed.
    if now.date()>=TWO_SLOT_START and h not in TWO_SLOT_HOURS:return False
    hours=HOURS+(BLOCK_HOUR,) if now.date()>=BLOCK_START else HOURS
    end=min((x for x in hours if x>h),default=24)
    return key[:10]==now.date().isoformat() and h<=now.hour<end
if __name__=='__main__':
    if '--require-active' in sys.argv[2:] and not active(sys.argv[1]):
        raise SystemExit('Outside an authorised London production slot')
    print(plan(sys.argv[1]))
