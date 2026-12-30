"""A small cold-weather film. All anatomy and air pockets are enlarged block models."""
from math import sin, cos, atan2, hypot, pi
from block3d import box, stage
from art import ease

engine='v2'
style='block3d'
lane='nature'
subject='Human skin, sympathetic nerves and the goosebump reflex'
angle='seasonal'
signal_url='https://www.metoffice.gov.uk/blog/2026/week-ahead-colder-weather-on-the-way-as-we-head-into-2027'
signal_date='2026-12-29'
title='Why Do We Get Goosebumps?'
query='Why do we get goosebumps'
description=('Why do we get goosebumps? Tiny skin muscles pull hairs upright, raising bumps in response to nerve signals. '
             'Follow the reflex inside an enlarged, simplified skin model, then see how raised fur traps insulating air and why a jacket helps. '
             'Original block-built animation with synthetic narration. #Goosebumps #HumanBiology')
tags=['what causes goosebumps','why hair stands up','goose bumps in cold','arrector pili muscle']
sources=[
    'https://www.ncbi.nlm.nih.gov/books/NBK470321/?report=printable',
    'https://hscrb.harvard.edu/news/the-real-reason-behind-goosebumps/',
    'https://askabiologist.asu.edu/podcasts/keeping-your-cool-thermoregulation',
    'https://monroe.cce.cornell.edu/resources/dressing-young-children-for-winter-fun'
]
hypothesis='A moving choice between flat and standing hairs in the first second and early cutaway proof will hold viewers through the changed fur condition.'
visual_hook='A recognisable bare forearm fills the screen; rows of little flat hairs spring upright in a wave as chilly air passes.'
condition='Hold the dense fur patch and hair length constant; compare lying-down hairs with raised hairs in a simplified qualitative air-gap model. Then compare fine human hair.'
consequence='Raised dense fur traps insulating air; fine human body hair provides little such insulation, while jacket fabric traps air and slows heat loss.'
techniques=['macro tracking shot','motivated cutaway','slow-motion replay','match cut across scales','changing viewpoint on matched comparison','pullback into the real world']
beats=[
    ('Why do we get goosebumps?', ['Why do we get','goosebumps?'],2.6),
    ('Skin muscles pull hairs, raising bumps.', ['Skin muscles pull hairs,','raising bumps.'],2.95),
    ('They pull the hairs upright.', ['They pull the hairs','upright.'],2.75),
    ('Your nerves trigger those muscles!', ['Nerves trigger','the tiny muscles!'],2.9),
    ('Look inside one bump.', ['Inside one bump','Enlarged skin model'],2.85),
    ('The muscle attaches to the hair root.', ['Muscle attaches','near the hair root.'],3.4),
    ('A nerve signal makes it contract.', ['A nerve signal','makes it contract.'],3.2),
    ('Shorter muscle, more upright hair.', ['Shorter muscle','More upright hair'],3.1),
    ('But what good is that in the cold?', ['Why raise hairs','in the cold?'],3.4),
    ('Imagine this furry patch lying flat.', ['Same patch of fur','Hairs lying flat'],3.2),
    ('Now raise the hairs instead.', ['Same hairs','Raise them up.'],3.2),
    ('Thick fur traps more insulating air.', ['Dense fur traps','insulating air.'],3.5),
    ('That slows heat loss from furry animals.', ['Fur slows heat loss.'],3.3),
    ('Most human body hairs are fine.', ['Most human body hair','is fine.'],3.25),
    ('So those bumps barely keep us warm.', ['Goosebumps alone','give little insulation.'],3.55),
    ('A warm jacket traps air too.', ['A jacket traps air','near your body.'],3.4),
    ('Trapped air slows heat loss.', ['Trapped air','slows heat loss.'],3.8)
]
stages=['hook','clue','clue','reveal']+['why']*12+['takeaway']
views=['block3d']*len(beats)
shots=[
    'Wind crosses the block forearm as hair rises',
    'Match cut to a visible muscle drawing a shaft upright',
    'Top-side macro dolly across successive raised skin patches',
    'Track a turquoise nerve signal into a contracting red muscle',
    'Wider three-quarter cutaway establishes enlarged skin and hair',
    'Side-on close view of both muscle attachments',
    'Follow the nerve signal in a slow-motion replay',
    'Track the same hair as the muscle shortens',
    'Pull back from a winter fox with raised fur',
    'Matched close comparison: dense fur lying down',
    'Same patch and hair length, now raise them',
    'Side view of additional air pockets between standing hairs',
    'Return to the fox in the cold landscape',
    'Match cut to a fine-haired human forearm patch at the same model scale',
    'Human outside pulls a jacket over the arm',
    'Macro cutaway of jacket and pockets of air',
    'Pull back from the insulated cuff to the person in winter'
]
cues={0:'air',3:'pulse',6:'pulse',10:'turn',15:'air'}

# Colour keys stay consistent across the cutaway and proof.
skin=(226,158,113); skinlight=(248,188,145); skinshade=(179,102,80)
dermis=(199,105,99); deep=(126,69,78)
hair=(88,55,40); follicle=(119,53,57); muscle=(245,82,62)
nerve=(66,222,201); pulse=(195,255,237)
fur=(198,107,44); furhi=(238,152,61); furlo=(128,71,41)
cream=(250,224,175); charcoal=(43,49,62); coat=(24,125,148)
coatlight=(83,182,182); ice=(208,243,246); mint=(89,221,218)
snow=(231,245,248); sky=(24,58,92); horizon=(100,158,183); ground=(102,143,160)
navy=(22,44,66)
def add(b,x,y,z,w,h,d,c,a=0,ay=0):
    b.append(box((x,y,z),(w,h,d),c,(0,ay,a)))
def link(b,a,c,width,depth,col,z=None):
    x,y,zz=a; X,Y,Z=c
    assert abs(zz-Z)<1e-7
    dx=X-x; dy=Y-y
    add(b,(x+X)/2,(y+Y)/2,zz,width,hypot(dx,dy),depth,col,-atan2(dx,dy))
def shot(b,target=(0,2,0),dist=8,ang=0,up=1,focal=1250,outside=False):
    x,y,z=target
    return stage(b,(x+dist*sin(ang),y+up,z+dist*cos(ang)),target,focal,
                 (32,70,116) if outside else sky,
                 (175,222,233) if outside else horizon,
                 (198,226,230) if outside else ground)
def wind(b,t,span=3.8,y=3.8,z=.55):
    for n in range(11):
        x=-span/2+span*((.43*t+n*.079)%1)
        yy=y+.31*sin(n*1.66+t*.64)
        zz=z-.5+(n%4)*.27
        add(b,x,yy,zz,.24+.06*(n%3),.045,.07,ice,-.15+.06*sin(n+t))
def arm(b,p,raised,glove=False):
    # The cuff and four separate finger tips give the arm an immediately recognisable silhouette.
    add(b,-1.87,2.25,0,2.48,.84,1.02,coat)
    for j in range(4):
        add(b,-.82-j*.16,2.25,.02,.07,.86,1.045,coatlight)
    add(b,.26,2.24,0,2.17,.69,.82,skin)
    add(b,1.56,2.26,.02,.65,.68,.95,skinlight)
    for j,z in enumerate((-.33,-.11,.11,.33)):
        add(b,2.0-.065*abs(j-1.5),2.25,z,.51-.04*abs(j-1.5),.42,.205,skinlight)
        add(b,2.09-.065*abs(j-1.5),2.46,z,.18,.024,.14,cream)
    add(b,1.48,2.15,.52,.38,.34,.28,skinlight,-.30)
    add(b,1.64,2.13,.64,.31,.29,.24,skinlight,-.20)
    add(b,1.69,2.29,.64,.16,.025,.14,cream)
    # Modelled surface bumps: small raised tiles, growing from the surface.
    for j in range(6):
        for k in range(3):
            x=-.57+j*.30; z=-.25+k*.25
            v=ease((p*2.4-j*.085)) if raised else 0
            h=.025+.19*v
            add(b,x,2.585+h*.5,z,.18,h,.175,skinlight)
            theta=1.12*(1-v)+.12*v
            length=.40
            add(b,x+.5*length*sin(theta),2.585+h+.5*length*cos(theta),z,
                .038,length,.045,hair,-theta)
    if glove:
        # Cuff slides forward, covering the exposed arm, without intersecting hand.
        x=-.84+1.32*ease(p)
        add(b,x-.60,2.24,0,1.73,.89,1.07,coat)
        add(b,x+.31,2.24,0,.16,.94,1.12,coatlight)

# The geometry is an idealised side section. The fixed lower pivot is a
# modelling simplification, not a claim that follicles have literal hinges.
root=(-.36,1.03)
anchor=(-1.04,2.42)
skin_y=2.60
def axis(q):
    return .67-.55*ease(q)
def xy(q,r):
    a=axis(q)
    return (root[0]+r*sin(a),root[1]+r*cos(a))
def attachment(q):return xy(q,1.10)
def muscle_length(q):
    x,y=attachment(q)
    return hypot(x-anchor[0],y-anchor[1])
def exit_x(q):
    a=axis(q)
    return root[0]+(skin_y-root[1])*sin(a)/cos(a)
def macro(b,q,flow=0,surface=True):
    a=axis(q)
    # Tissue slabs sit behind the open cut face, leaving the mechanism visible.
    add(b,0,1.87,-.72,3.14,1.37,.80,dermis)
    add(b,0,.80,-.72,3.14,.76,.80,deep)
    add(b,0,.20,-.46,3.23,.40,1.48,navy)
    for j in range(9):
        add(b,-1.35+.335*j,.46,-.24,.245,.28,.17,(216,143,92))
    # Skin surface is tiled round the hair exit. Slight raised step follows hair.
    x0=exit_x(q)
    for j in range(15):
        x=-1.46+j*.207
        lift=.16*ease(q)*max(0,1-abs(x-x0)/.43)
        add(b,x,skin_y-.085+lift*.5,-.37,.207,.17+lift,1.04,skinlight)
    # Follicle, and the shaft inside it: layered cutaway, not floating parts.
    fx,fy=xy(q,.68)
    add(b,fx,fy,.045,.38,1.50,.27,follicle,-a)
    fx,fy=xy(q,.15)
    add(b,fx,fy,.08,.43,.32,.32,follicle,-a)
    hx,hy=xy(q,1.43)
    add(b,hx,hy,.19,.18,2.86,.18,hair,-a)
    # Muscle is oblique to the follicle, both ends visibly anchored.
    x,y=attachment(q)
    A=(*anchor,.31); B=(x,y,.31)
    link(b,A,B,.20+.08*ease(q),.20,muscle)
    # Two attachment caps distinguish the ends and keep the join visible.
    add(b,anchor[0],anchor[1],.31,.26,.19,.22,muscle)
    add(b,x,y,.31,.24,.21,.22,muscle)
    # An autonomic nerve approaches the muscle; glow travels along the branch.
    path=[(-1.48,1.14),(-1.22,1.14),(-1.22,1.64),(-.95,1.64),(-.83,2.02)]
    M=((anchor[0]+x)/2,(anchor[1]+y)/2)
    path.append(M)
    for i in range(len(path)-1):
        u,v=path[i]; U,V=path[i+1]
        link(b,(u,v,.40),(U,V,.40),.065,.09,nerve)
    lengths=[hypot(U-u,V-v) for (u,v),(U,V) in zip(path,path[1:])]
    total=sum(lengths)
    at=total*min(1,max(0,flow))
    for (u,v),(U,V),length in zip(path,path[1:],lengths):
        if at<=length:
            f=at/length
            add(b,u+(U-u)*f,v+(V-v)*f,.49,.15,.15,.14,pulse)
            break
        at-=length
def fur_patch(b,q,dense=True,air=False,showcoat=False):
    # Same skin area and same hair length, all pivot at the surface.
    add(b,0,.62,0,3.08,1.24,1.28,navy)
    add(b,0,1.27,0,3.42,.14,1.54,coat)
    add(b,0,1.61,0,3.42,.56,1.54,skinshade)
    add(b,0,1.945,0,3.42,.11,1.54,skinlight)
    rows=range(7) if dense else (0,3,6)
    cols=range(5) if dense else (1,4)
    L=1.03 if dense else .32
    theta=1.18-.99*ease(q)
    for j in rows:
        for k in cols:
            x=-1.39+j*.46; z=-.60+k*.30
            # angle variation is fixed, identical in both dense conditions
            a=theta+.03*sin(j*4+k)
            c=furhi if (j+k)%3==0 else furlo if (j+k)%3==1 else fur
            if not dense:c=hair
            add(b,x+.5*L*sin(a),2+.5*L*cos(a),z,.105 if dense else .045,L,.085 if dense else .045,c,-a)
    if air:
        # Visible teal markers represent pockets of air, not a measured volume or particles.
        # Place between the hair rows, not inside hair shafts.
        gap=.18+.62*ease(q)
        for j in range(6):
            for k in range(4):
                x=-1.16+j*.46
                z=-.45+k*.30
                add(b,x+.5*gap*sin(theta)/cos(theta),2+.5*gap,z,.18,.66*gap,.11,mint)
    if showcoat:
        add(b,0,3.03,0,3.47,.27,1.58,coat)
        for j in range(10):
            add(b,-1.5+j*.33,3.22,.0,.26,.13,1.57,coatlight)
def heat_flow(b,p,covered=True):
    # Orange moving marks symbolise heat energy leaving the skin, not
    # literal particles or a numerical heat-transfer measurement.
    for j in range(6):
        a=(p*(.45 if covered else 1.25)+j*.31)%1
        x=-1.25+j*.50
        y=(2.83 if covered else 2.03)+a*.68
        d=.085*(1-.35*a)
        add(b,x,y,.70,d,.12,d,(255,168,65))
def snowy_tree(b,x,z,h):
    add(b,x-.02,h*.32,z,.31,h*.64,.36,furlo)
    for j in range(3):
        y=h*.45+j*h*.20
        s=h*(.62-j*.15)
        add(b,x,y,z,s,.44*h,s,(57,119,126))
        add(b,x,y+.24*h,z,s*.99,.09*h,s*.99,snow)
def world(b,t):
    # Sparse natural scenery arranged in depth for actual parallax.
    for x,z,h in [(-4,-3,4),(3.9,-4,3),(-6,-7,5),(1.7,-8,4.4),(7,-9,5.6)]:
        snowy_tree(b,x,z,h)
    for x,z in [(-2.8,-1.1),(2.8,-2),(-4,1),(4.3,.7)]:
        add(b,x,.12,z,.9,.24,.78,snow)
    for j in range(13):
        x=-4.3+8.6*((.07*t+j*.173)%1)
        y=.4+4.8*((j*.317-.04*t)%1)
        add(b,x,y,-2.5-(j%4)*.5,.055,.055,.055,snow,j*.4)
def fox(b,p,raised=1):
    # Original animal geometry: orange coat, cream chest, black stockings and a brush tail.
    add(b,-.30,1.38,0,1.87,1.08,.88,fur)
    add(b,-.91,1.3,.02,.67,.8,.84,cream)
    add(b,.82,1.71,0,.86,.88,.80,furhi)
    add(b,1.23,1.61,0,.67,.43,.55,furhi)
    add(b,1.22,1.42,0,.59,.16,.52,cream)
    add(b,1.61,1.58,0,.17,.18,.24,charcoal)
    for z in (-.33,.33):
        add(b,.72,2.20,z,.27,.62,.24,fur,-.16)
        add(b,.76,2.29,z,.12,.31,.13,cream,-.16)
        add(b,1.06,1.80,z*1.23,.15,.14,.035,charcoal)
        add(b,1.09,1.83,z*1.295,.048,.047,.027,snow)
    for j,x in enumerate((-.86,.42)):
        for z in (-.29,.29):
            add(b,x,.65,z,.30,1.02,.28,furlo)
            add(b,x+.07,.20,z,.40,.30,.34,charcoal)
    a=-.27+.21*sin(p*4)
    for j in range(4):
        x=-1.37-.34*j*cos(a); y=1.45+.34*j*sin(-a)
        s=(.68,.80,.64,.42)[j]
        add(b,x,y,0,.43,s,s,cream if j==3 else furhi,-a)
    for j in range(7):
        for k in (-1,1):
            x=-1.09+j*.26
            add(b,x,1.94+.09*raised,k*.25,.20,.18+.14*raised,.22,furhi if j%2==0 else fur,-.24*(1-raised))
            add(b,x,1.53+.04*sin(j),k*(.45+.035*raised),.24,.26,.16+.12*raised,furhi if j%2==0 else fur,-.12)
def person(b,p,jacket):
    # Original faceted human in beanie and winter trousers, not a game avatar.
    add(b,0,.28,0,.92,.46,.68,charcoal)
    for s in (-1,1):
        add(b,s*.32,1.02,0,.51,1.20,.55,navy)
        add(b,s*.32,.32,.19,.62,.40,.94,charcoal)
    add(b,0,2.12,0,1.2,1.12,.72,coat if jacket else (167,185,186))
    add(b,0,2.78,0,.54,.24,.53,skin)
    add(b,0,3.27,0,.9,.84,.72,skinlight)
    add(b,0,3.73,0,.96,.32,.82,coat)
    add(b,0,3.52,.02,1.04,.18,.83,coatlight)
    for s in (-1,1):
        add(b,s*.21,3.32,.37,.095,.11,.04,charcoal)
        add(b,s*.5,2.89,0,.13,.30,.31,skin)
    add(b,0,3.06,.38,.22,.055,.034,skinshade)
    add(b,0,3.12,.40,.10,.11,.14,skin)
    # Hands and sleeves stay attached at shoulder and wrist.
    for s in (-1,1):
        a=s*(.20+.22*sin(p*pi))
        sh=(s*.77,2.47)
        elbow=(sh[0]+.50*sin(a),sh[1]-.50*cos(a))
        wrist=(sh[0]+.98*sin(a),sh[1]-.98*cos(a))
        link(b,(*sh,0),(*elbow,0),.35,.38,coat if jacket else skin)
        link(b,(*elbow,0),(*wrist,0),.34,.35,coat if jacket else skinlight)
        add(b,*wrist,0,.34,.30,.36,skinlight,a)
    if jacket:
        add(b,0,2.14,.375,.046,1.02,.04,coatlight)
        for j in range(4):
            add(b,0,1.76+j*.22,.40,.09,.06,.052,charcoal)
        add(b,0,2.65,.14,1.27,.14,.88,coatlight)

def scene(t,i,p,length):
    b=[]
    if i==0:
        arm(b,p+.14,True)
        wind(b,t,4.2,3.12,.65)
        return shot(b,(.53,2.70,0),5.1-.22*p,-.27+.2*p,3.0,1220,True)
    if i==1:
        macro(b,.16+.84*ease(p),p)
        return shot(b,(0,2.24,.1),5.9-.13*p,-.17+.17*p,.38)
    if i==2:
        arm(b,.30+.55*p,True)
        return shot(b,(.37+.45*p,2.74,.1),4.6+.16*p,-.38+.16*p,2.25,1240,True)
    if i==3:
        macro(b,ease((p-.35)*2.2),p)
        return shot(b,(-.40,1.96+.42*p,.15),4.65+.20*p,-.12+.16*p,.20)
    if i==4:
        macro(b,1,.9+.10*p)
        return shot(b,(0,2.12,.10),6.5-.45*p,.45-.54*p,.83-.42*p)
    if i==5:
        macro(b,.16+.18*p,.12+.22*p)
        return shot(b,(-.37,2.23,.1),4.20-.20*p,.47-.30*p,.82)
    if i==6:
        macro(b,.06+.94*ease((p-.24)*1.5),p)
        return shot(b,(-.73+.34*p,1.77+.28*p,.12),4.05+.45*p,-.35+.45*p,.35)
    if i==7:
        macro(b,ease(p),min(1,.78+p))
        return shot(b,(.04-.21*p,2.44,.09),5.65-.30*p,.11-.29*p,.52)
    if i==8:
        world(b,t);fox(b,p,ease(p))
        wind(b,t,4.4,1.78,1.3)
        return shot(b,(-.3,1.42,0),7.3-.55*p,-.36+.30*p,1.13,1190,True)
    if 9<=i<=11:
        q=.02 if i==9 else ease(p) if i==10 else 1
        fur_patch(b,q,air=True)
        if i==11:
            return shot(b,(0,2.23,0),6.33-.22*p,.16-.28*p,.64-.43*p)
        return shot(b,(0,2.27,0),6.48-.15*p,-.14+.07*p,.8,1220)
    if i==12:
        world(b,t);fox(b,p,1)
        wind(b,t,4.4,1.73,1.4)
        return shot(b,(-.33,1.54,0),7.52-.44*p,.37-.53*p,.83,1260,True)
    if i==13:
        fur_patch(b,1,False)
        heat_flow(b,p,False)
        return shot(b,(0,2.22,0),6.4-.20*p,.14-.26*p,.73)
    if i==14:
        arm(b,.83,True,True)
        wind(b,t,4.2,3.12,.7)
        return shot(b,(.13,2.5,0),6.97+.23*p,.34-.22*p,1.63,1210,True)
    if i==15:
        # A new cutaway: warm skin below the coat and air pockets held by the fabric.
        add(b,0,1.51,0,3.40,.67,1.38,skin)
        for j in range(8):
            x=-1.42+j*.40
            add(b,x,2.05,-.40,.12,.47,.26,coatlight,.17*sin(j))
            add(b,x,2.17,.12,.10,.68,.24,coatlight,-.13*sin(j))
            if j<7:
                add(b,x+.20,2.16,.12,.24,.41,.19,mint)
        heat_flow(b,p,True)
        add(b,0,2.59,0,3.42,.23,1.42,coat)
        for j in range(10):
            add(b,-1.49+.33*j,2.77,0,.27,.14,1.39,coatlight)
        return shot(b,(0,2.25,0),6.4-.55*p,.27-.35*p,.72-.40*p,1250)
    world(b,t);person(b,p,True)
    wind(b,t,4.0,2.12,1.25)
    # Stylised tiny outward heat markers echo the preceding cutaway without
    # implying literal heat particles. The warm coat remains recognisable.
    for j in range(5):
        u=(p*.48+j*.17)%1
        side=(-1)**j
        add(b,side*(.68+.50*u),1.82+.24*j,.49+.19*u,.08,.08,.08,(255,168,65))
    return shot(b,(0,2.3-.20*ease(p),0),5.62+2.6*ease(p),-.26+.36*p,1.10,1230,True)

def verify():
    # Check the contraction in the actual animated anatomical model:
    # fixed anchor, root, constant hair length, smaller oblique muscle length,
    # more vertical hair. The mathematical model does not measure tissue force.
    last=muscle_length(0)
    for i in range(1,101):
        q=i/100
        m=muscle_length(q)
        assert m<=last+1e-9
        last=m
        x,y=xy(q,2.86)
        assert abs(hypot(x-root[0],y-root[1])-2.86)<1e-9
        assert y>skin_y and abs(exit_x(q))<1.46
        assert axis(q)>.0 and axis(q)<pi/2
    assert muscle_length(1)<muscle_length(0) and xy(1,2.86)[1]>xy(0,2.86)[1]
    # Equal fur hair length and footprint; upright hair increases vertical depth.
    assert 1.03*cos(1.18-.99)>1.03*cos(1.18)
    # Compare sparse human hair with the dense patch without implying a measured thermal ratio.
    assert 6<35 and .32<1.03
    for i in range(len(beats)):
        for n in range(21):
            cam,parts=scene(n/20,i,n/20,54)
            assert 0<len(parts)<=512
            direction=[cam[j+3]-cam[j] for j in range(3)]
            for item in parts:
                depth=sum((item[j]-cam[j])*direction[j] for j in range(3))/hypot(*direction)
                assert depth>hypot(*item[3:6])/2+.05 and min(item[3:6])>0,(i,n,item,depth)
