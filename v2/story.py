"""One mechanical clock and edit decision list for both treatments."""
from pathlib import Path
from bisect import bisect_right
import json, math
FPS=30
lines=json.loads(Path(__file__).with_name('lines.json').read_text())
cuts=[round(t*FPS) for t,_ in lines]
chapters=['INSIDE A PETROL ENGINE','THE CONNECTING ROD','THE CRANK PIN','LIKE A BIKE PEDAL',
          'CENTRED PIN  /  MODEL','OFFSET RESTORED','01   INTAKE','02   COMPRESSION','03   POWER',
          '04   EXHAUST','ONE CYLINDER','THE FLYWHEEL','THE CLUTCH','REAR-WHEEL DRIVE',
          'FINAL DRIVE','REAR AXLE','AT THE TYRE','ON THE ROAD']
captions=[
 ('How does a piston','turn your wheels?'),
 ('A rod turns the crankshaft.','Gears drive the wheels.'),
 ('Watch the gold pin','go round.'),
 ('It sits off centre,','like a bicycle pedal.'),
 ('Pin in the centre?','The push can’t turn it.'),
 ('Move the pin out.','That gives you leverage.'),
 ('The piston drops,','drawing in air and fuel.'),
 ('Both valves close.','The mixture gets squeezed.'),
 ('A spark lights it.','Expanding gas pushes down.'),
 ('Up goes the piston.','Exhaust gas flows out.'),
 ('Two turns.','One power stroke.'),
 ('The flywheel stores','energy between pushes.'),
 ('The clutch connects','engine and gearbox.'),
 ('The gearbox spins','a long shaft.'),
 ('Gears at the back','turn the drive sideways.'),
 ('Two shafts drive','the rear wheels.'),
 ('The tyres push','back on the road.'),
 ('The road pushes','the car forwards!')]
def clock(n):
    i=bisect_right(cuts,n)-1
    p=(n-cuts[i])/(cuts[i+1]-cuts[i])
    if i<=3: turns=.08+n/30*.72
    elif i==4: turns=0
    elif i==5: turns=1.085+.915*p
    elif i<=9: turns=.5*(i-6+p)
    elif i==10: turns=2*p
    else: turns=2+(n-cuts[11])/FPS*1.14
    return i,p,math.tau*turns
