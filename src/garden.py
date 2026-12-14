def frontpanels(x,y,W,pitch,bays):
    group('Folding_screens')
    box((x,y,.52),(pitch,.18,.08),'dark')
    for sign in (-1,1):
        for j in range(bays//2):
            cx=x+sign*(W-(j+.5)*pitch)
            # The gaming bay is open to the courtyard above the low rail.
            if bays==5 and j==1:
                block(cx,y,.79,pitch-.16,.12,.61)
                for z,h,m in [(.73,.46,'jade'),(.738,.364,'gold'),(.738,.32,'reedSilk'),(.526,.06,'red'),(.963,.07,'red'),(1.17,.051,'red')]:
                    box((cx,y,z),(pitch-.236,.104+(h<.43)*.01+(h<.36)*.01,h),m)
                continue
            block(cx,y,1.98,pitch-.16,.135,3)
            for k in range(4):
                q=pitch*.25;u=cx+(k-1.5)*q
                box((u,y,.97),(q-.02,.103,.96),'red')
                box((u,y,.98),(q-.15,.122,.73),'dark')
                box((u,y,.98),(q-.22,.13,.64),'red')
                for i in (-1,1):
                    box((u+i*(q/2-.025),y,2),(.05,.176,3),'dark')
                    for s in (-1,1):beam((u,y,2.37+i*.56),(u+s*(q*.46),y,2.37),.045,.036,'wood')
                for z in (1.46,1.69,1.79,2.99,3.09,3.38):
                    box((u,y,z),(q,.098,.048),'dark')
                for z in (1.52,3.34):box((u,y,z),(q,.064,.021),'gold')
                for v in (-.27,-.146,0,.146,.27):box((u+q*v,y,2.43),(.024,.056,1.91),'dark')
M('terrace','#cebea0')
def slab(x,y,w,d,z,m):
    group('Paving_'+m)
    box((x,y,z-.12),(w,d,.24),m);floor(x,y,z,w,d)
def rail(x,y,X,Y,z=.48):
    group('Carved_balustrade')
    length=hypot(X-x,Y-y);n=max(1,round(length/1.65))
    def a(t,h):return (x+(X-x)*t,y+(Y-y)*t,z+h)
    block((x+X)/2,(y+Y)/2,z+.41,abs(x-X)+.1,abs(y-Y)+.1,.82)
    for i in range(n+1):
        p=i/n
        for h,w,l,m in [(.42,.116,.84,'red'),(.1,.18,.2,'stone'),(.79,.15,.09,'jade'),(.88,.14,.08,'red'),(.936,.146,.032,'gold')]:box(a(p,h),(w,w,l),m)
        ball(a(p,1.01),(.073,.073,.095),'ridge',8,4)
        if i==n:continue
        beam(a(p,.343),a(p+1/n,.343),.07,.49,'jade')
        beam(a(p+.044/n,.348),a(p+.956/n,.348),.078,.391,'gold')
        beam(a(p+.061/n,.348),a(p+.939/n,.348),.081,.358,'reedSilk')
        for k in range(6):ball(a(p+(k+.5)/(6*n),.35),(.055,.055,.038),'gold',10,5)
    for h,w,m in [(.17,.072,'red'),(.58,.085,'red'),(.635,.024,'gold'),(.755,.094,'red')]:beam(a(0,h),a(1,h),w,w,m)
def steps(x,y,w):
    for i in range(2):
        slab(x,y-.22-i*.44,w,.44,.32-.16*i,'stone')
def lantern(x,y,z):
    group('Silk_lantern')
    rod((x,y,z),(x,y,z+.56),.016,'dark')
    ball((x,y,z-.19),(.254,.254,.315),'lamp',16,10)
    for i in range(10):
        t=tau*i/10
        def a(j):
            u=(j/6-.5)*2.23
            return x+.256*cos(t)*cos(u),y+.256*sin(t)*cos(u),z-.19+.32*sin(u)
        for j in range(6):rod(a(j),a(j+1),.006,'red',4)
    for h in (.11,-.49):
        rod((x,y,z+h-.04),(x,y,z+h+.04),.127,'dark',12);rod((x,y,z+h-.01),(x,y,z+h+.01),.132,'gold',12)
    rod((x,y,z-.53),(x,y,z-.8),.024,'red',8,.048)
def door(x,y,w,sign,angle):
    group('Lattice_door',0,[x,y,sign,angle])
    a=x+sign*w/2
    for off in (-1,1):
        box((a+off*(w/2-.05),y,2),( .10,.125,3),'red')
    for z,h in [(.59,.16),(1.35,.15),(1.65,.095),(3.37,.19)]:
        box((a,y,z),(w,.115,h),'red');box((a,y,z),(w,.125,.016),'gold')
    box((a,y,.97),(w-.16,.075,.63),'dark');box((a,y,.97),(w-.26,.094,.48),'red')
    for i in range(1,10):box((a+w*(i/10-.5),y,2.35),(.026,.047,1.95),'dark')
    for z in (1.91,2.16,2.9,3.15):box((a,y,z),(w,.057,.032),'dark')
    for i in (-1,1):
        for j in (-1,1):beam((a,y,2.53+.62*i),(a+j*.42*w,y,2.53),.067,.04,'red')
    ball((a+sign*(w*.5-.1),y-.09,1.46),(.064,.056,.08),'gold')
def drape(x,y,w,side):
    group('Brocade_curtain')
    for start,end,k,m in [(0,.94,16,'clothIvory'),(.94,.97,1,'silk'),(.97,1,1,'clothSage')]:
        v=[];f=[]
        for j in range(k+1):
            t=start+(end-start)*j/k;g=exp(-((t-.69)/.17)**2)
            for i in range(31):
                u=i/30
                v.append((x+side*(u*w*(1-.76*g)+.09),y+.084*sin(u*pi*14+.8*t)+.042*cos(9*t),3.5-t*(2.91-.1*sin(pi*u)-.042*cos(u*pi*14))))
                a=j*31+i
                if j*i:f.append((a-32,a-31,a,a-1))
        mesh(v,f,m,True)
    box((x+side*.22,y,1.5),(.48,.18,.11),'gold')
M('reedSilk','#d2aa6d')
zone('01 · 御沟与庭除')
slab(-9.5,0,43,36,0,'yard');slab(21.5,7.5,19,21,0,'yard')
slab(27.5,-8.5,7,11,0,'yard');slab(21.5,-16,19,4,0,'yard')
slab(18,-8.5,12,11,-1.05,'soil')
group('Water');mesh([(12,-14,-.25),(24,-14,-.25),(24,-3,-.25),(12,-3,-.25)],[(0,1,2,3)],'pond')
for x,y,w,d in [(11.9,-8.5,.34,11),(24.1,-8.5,.34,11),(18,-2.9,12,.34),(18,-14.1,12,.34)]:
    group('Canal_bank');box((x,y,-.55),(w,d,1.06),'basewall');box((x,y,.01),(w+.06,d+.06,.09),'stone')
for x,y,X,Y in [(-31,-18,31,-18),(-31,18,31,18),(-31,-18,-31,18),(31,-18,31,18)]:
    gardenwall(x,y,X,Y);block((x+X)/2,(y+Y)/2,1.6,abs(x-X)+.4,abs(y-Y)+.4,3.2)
for x,y,w,d,st,ft,nm in [(0,9,16,8,0,1,'02 · 弈棋与织绣'),(-20,8,12,7,1,0,'03 · 写照'),(20,8,12,7,1,3,'04 · 梳妆'),(2,-7,12,7,2,2,'05 · 乐舞平轩')]:
    zone(nm);D=d/2;W=w/2;L=x-W-1;R=x+W+1;front=y-D-1.4;back=y+D+1
    slab(x,y-.2,w+2,d+2.4,.48,'terrace' if st!=2 else 'deck')
    group('Dais')
    box((x,y-.2,.08),(w+1.83,d+2.25,.48),'basewall')
    steps(x,front,4)
    if st!=2:
        for sign in (-1,1):rail(x+sign*2.2,front+.15,x+sign*(W+.83),front+.15)
        block(x,y+D,2,w,.19,3)
        for xx in [x-W,x+W]:
            for s in (-1,1):block(xx,y+s*(D+1.28)/2,2,.19,D-1.28,3)
    else:
        for j in range(2):
            slab(x,back+.22+j*.44,4,.44,.32-j*.16,'stone')
            for xx in [L-.22-j*.44,R+.22+j*.44]:slab(xx,y,.44,3.46,.32-j*.16,'stone')
    hall(x,y,w,d,st)
    bays=5 if w==16 else 3;pitch=w/bays
    if st!=2:frontpanels(x,y-D,W,pitch,bays)
    for i in range(bays+1):
        for yy in (y-D,y+D):block(x-W+pitch*i,yy,2,.34,.34,3.2)
    for s in (-1,1):
        block(x+s*W,y,2,.34,.34,3.2)
        lantern(x+s*(W-.62),y-D-.56,3.38)
        drape(x+s*W,y-D-.18,1.26,-s)
        if st!=2:door(x+s*(pitch*.5-.175),y-D,pitch*.5-.19,-s,1.45 if not st else 1.26)
    if 'furnish' in globals():furnish(x,y,ft)
zone('06 · 水廊')
slab(18,-6,2.5,6,.14,'stone')
slab(21.625,-8.495,4.75,2.20,.14,'stone')
for x,y,X,Y in [(16.84,-3.08,16.84,-8.89),(19.15,-3.08,19.15,-7.30),(19.31,-7.48,23.93,-7.48),(16.84,-8.91,19.18,-8.91),(19.27,-9.51,23.91,-9.51)]:rail(x,y,X,Y,.14)
for s in (-1,1):
    gallery(s*9,8.6,s*13,8.6)
    floor(s*11,8.6,.48,4,2.6)
    for yy in (7.46,9.74):
        for xx in (9.14,12.86):block(s*xx,yy,1.95,.2,.2,3)
gallery(-27,-14,-7,-14);floor(-17,-14,.48,20,2.6)
for yy in (-15.11,-12.89):
    for xx in (-22.75,-11.25):block(xx,yy,.91,8.5,.12,.86)
zone('07 · 庭树花石')
rand=random.Random(77)
# Chiselled stone with staggered joints and shallow bevels
for i,c in enumerate(('b3afa1','aaa899','bab6a6','b6b1a2','b1ae9f','b8b5a7')):M('Paver'+str(i),'#'+c)
def pavement(x1,y1,x2,y2):
    group('Courtyard_flagstones')
    for j in range(round((y2-y1)*1.5)):
        y=y1+(j+.5)*(y2-y1)/round((y2-y1)*1.5)
        b=(y2-y1)/round((y2-y1)*1.5)/2-.003
        t=x1
        while t<x2-.001:
            e=min(x2,t+(.65 if abs(t-x1)<.001 and j%2 else 1.30))
            a=(e-t)*.5-.003;x=(e+t)*.5
            vs=[(x+u*(a-g),y+v*(b-g),z) for z,g in [(.001,0),(.006,.007)] for u,v,_ in cube[:4]]
            mesh(vs,cf[1:],'Paver'+str(rand.randrange(6)))
            t=e
pavement(-31,-18,12,18);pavement(12,-3,31,18);pavement(24,-14,31,-3);pavement(12,-18,31,-14)

def garden(x,y,w,d):
    block(x,y,.23,w,d,.46)
    group('Raised_bed');box((x,y,.025),(w,d,.17),'soil')
    for s in (-1,1):
        box((x+s*w/2,y,.074),(.115,d+.14,.19),'stone');box((x,y+s*d/2,.074),(w,.115,.19),'stone')
    rg=random.Random(round((x+32)*237+y*51))
    group('Moss_and_grasses')
    for j in range(86):
        a=x+rg.uniform(-.47,.47)*w;b=y+rg.uniform(-.47,.47)*d
        c=rg.choice(['grass','bud','moss'])
        if j%4==0:
            ball((a,b,.110),(rg.uniform(.08,.27),rg.uniform(.07,.25),rg.uniform(.03,.067)),c,7,3)
        for i in range(7):
            t=i*.91;h=rg.uniform(.04,.23);s=rg.uniform(.03,.115)
            m=.014*sin(t);n=.014*cos(t)
            mesh([(a-m,b+n,.098),(a+m,b-n,.098),(a+s*cos(t),b+s*sin(t),.10+h)],[(0,1,2)],c)
M('grass','#7a8547');M('bud','#91964e');M('moss','#516334')
if 'tree' in globals():
    for x,y,w,d,kind,s in [(-25,-3,6,7,'pine',1.39),(-13,-2,5,5,'plum',1.05),(-18,-7.9,4,3,'willow',1.21),(29.1,-3.05,2.4,3,'willow',1.08),(29.2,-15.72,2.51,3.25,'willow',.89),(9.24,1.1,1.57,2.8,'plum',1.09),(14.6,-15.67,4.12,2.45,'pine',1.28),(21.7,-15.65,2.45,2.38,'plum',1.16),(-6.82,1,3.56,2.8,'pine',.9),(28,13.9,4,5,'pine',1.27),(-26,14.9,5,4,'plum',1.24),(-10,14.8,4,4,'pine',1.08),(10.8,14.8,4,4,'plum',1.1),(-22,-9.5,6,3,'plum',1.04)]:
        garden(x,y,w,d)
        group('Spring_'+kind);tree(x,y,.1,s,kind);block(x,y,1,.47,.47,2)
        for i in range(4):
            u=x+rand.uniform(-.36,.36)*w;v=y+rand.uniform(-.36,.36)*d
            group('Peony');shrub(u,v,.11,rand.uniform(.58,1.14))
        group('Taihu');rock(x+.27*w,y+.14*d,.09,.65)
    for x,y,s in [(12.5,-13.36,.78),(14,-13.51,.56),(23.42,-4.3,.85),(-23,-4,1.5),(-10.8,-3,.97)]:
        group('Lake_rock');rock(x,y,-.54 if x>6 else .03,s)
    for i in range(16):
        x=-35 if i<5 else 35 if i<10 else (i-13)*10
        y=(i%5-2)*8 if i<10 else 22
        group('Distant_pines');tree(x,y,-.6,rand.uniform(1.25,2.4),'pine')
M('leafLotus','#548658');M('leafLight','#91a855');M('petal','#f3b3ae')
group('Duckweed')
for x,y in [(13.65,-6),(14,-12.12),(22,-5),(22,-12),(18,-11.4),(14,-4.2)]:
    for i in range(45):
        a=x+rand.uniform(-1.4,1.4);b=y+rand.uniform(-.75,.75);r=rand.uniform(.021,.099)
        ball((a,b,-.236+rand.random()*.009),(r,r,.003),rand.choice(['leafLotus','leafLight']),8,2)
group('Scattered_petals')
for x,y in [(-13,-2),(9.24,1.1),(21.7,-15.65),(-22,-9.5)]:
    for i in range(165):
        a=x+rand.gauss(0,2.45);b=y+rand.gauss(0,2.45)
        if 12<a<24 and -14<b<-3:continue
        ball((a,b,.012),(.013,.034,.005),'petal',5,2)
zone('08 · 秋千')
group('Swing_frame')
for x in (26.58,29.42):
    rod((x,-8.5,0),(x,-8.5,5.48),.083,'red',12,.05);block(x,-8.5,2,.25,.25,4)
    for h in [.11,.34,4.21,5.45]:rod((x,-8.5,h),(x,-8.5,h+.07),.114,'gold',12)
    mesh([(x,-8.5,5.42),(x+.76,-8.5,5.28),(x,-8.5,5.07)],[(0,1,2)],'silk')
    ball((x+.17,-8.5,5.25),(.071,.016,.071),'red')
rod((26.31,-8.5,4.04),(29.69,-8.5,4.04),.096,'red',12)
for u in (27.5,28.5):
    for q in (-.058,.058):
        rod((u+q-.014,-8.5,4.04),(u+q+.014,-8.5,4.04),.12,'gold',22)
group('Swing',0,[28,-8.5,0,0])
for x in (27.5,28.5):rod((x,-8.5,.65),(x,-8.5,4.04),.021,'silk',8)
box((28,-8.5,.67),(1.28,.43,.085),'wood')
for a in [27.5,28.5]:
    for i in range(13):
        rod((a,-8.5,.73+i*.019),(a,-8.5,.745+i*.019),.036,'red' if i%4 else 'gold',12)
    for q in [-1,1]:
        rod((a,-8.5,1.05),(a,-8.5+q*.176,.65),.014,'reedSilk')
        ball((a,-8.5+q*.176,.706),(.03,.03,.031),'gold',10,5)
zone('09 · 远山与宫垣')
M('distant','#4f766e');M('mist','#567168')
group('Land')
box((0,0,-1.25),(520,520,.24),'soil')
for x,y,w,d in [(0,58,160,80),(0,-58,160,80),(-55.5,0,49,36),(55.5,0,49,36)]:box((x,y,-.16),(w,d,.24),'soil')
for j in range(2):
    group('Distant_Range')
    vs=[];fs=[];n=340
    for k in range(10):
        for i in range(n):
            t=i*tau/n
            r=76+j*39+k*5+rand.uniform(-1,1)
            h=(.52+.23*cos(7*t+j)+.17*sin(12*t-3*j)+.09*sin(25*t)+.048*cos(65*t)+rand.uniform(-.021,.021))*(13+10*j)
            vs.append((r*cos(t),.83*r*sin(t),h*sin(pi*k/9)**1.45-1.3))
            p=k*n+i;q=k*n+(i+1)%n
            if k:fs.append((p-n,p,q,q-n))
    mesh(vs,fs,'mist' if j else 'distant',True)
if 'outer' in globals():outer()
zone('10 · 南门')
group('South_gate')
for x in [-2.1,2.1]:
    rod((x,-17.62,0),(x,-17.62,3.58),.215,'red',16)
    rod((x,-17.62,0),(x,-17.62,.32),.31,'stone',12)
    lantern(x,-17.08,2.83)
group('Studded_portal')
for s in [-1,1]:
    box((s,-17.68,1.53),(1.987,.23,3.06),'red')
    for i in range(6):
        for j in range(6):ball((s*(.2+i*.318),-17.55,.3+j*.475),(.045,.036,.045),'gold',8,4)
    rod((s*.235,-17.5,1.47),(s*.235,-17.59,1.47),.126,'gold',12)
box((0,-17.54,3.2),(5.06,.36,.32),'jade')
box((0,-17.48,3.03),(4.37,.36,.046),'gold')
_covered_eaves(5.6,*_palace_axis(-2.8,-17.9,2.8,-17.9)[1:],3.48,1.47,.817,False)
block(0,-17.65,1.56,4.4,.34,3.1)

zone('11 · 远树')
for k,c in enumerate(('425947','617040','53623e','7c8144','354f46')):M('Grove'+str(k),'#'+c)
for sector in range(12):
    group('Grove')
    for i in range(61):
        t=tau*(sector+rand.random())/12
        r=rand.uniform(56,99);x=r*cos(t);y=r*sin(t)*.82
        if -55<x<55 and -28<y<45:continue
        z=rand.uniform(3.15,8.4);rad=rand.uniform(1.68,3.42)
        rod((x,y,-1.22),(x,y,z),.29,'dark',5,.105)
        mat='Grove'+str(rand.randrange(5))
        for j in range(9):
            b=rad*rand.uniform(.47,.925);u=x+rad*cos(j*1.4)*.68;v=y+rad*sin(j*1.4)*.68
            a=z+rand.uniform(-.98,1.55)
            vs=[(u,v,a+b*.54),(u,v,a-b*.58)]
            fs=[]
            for q in range(11):
                r0=b*rand.uniform(.61,1.3);t0=q*tau/11
                vs.append((u+r0*cos(t0),v+r0*sin(t0),a+rand.uniform(-.64,.66)))
                fs.extend([(0,2+q,2+(q+1)%11),(1,2+(q+1)%11,2+q)])
            mesh(vs,fs,mat,True)
zone('12 · 汀芷')
group('Reeds')
for x,y in [(12.53,-12),(21,-13.64),(23.6,-11),(23.54,-4),(14,-3.5),(12.43,-5.3)]:
    for i in range(93):
        a=x+rand.uniform(-.36,.36);b=y+rand.uniform(-.26,.26)
        h=rand.uniform(.14,.86);t=rand.uniform(0,tau);dx=.34*cos(t)*h;dy=.34*sin(t)*h
        mesh([(a-.015,b,-.36),(a+.015,b,-.36),(a+dx*.28+.022,b+dy*.3,h*.62-.27),(a+dx*.28-.022,b+dy*.3,h*.62-.27),(a+dx,b+dy,h-.25)],[(0,1,2,3),(3,2,4)],rand.choice(['grass','leafLotus','leafLight']))
for x,y in [(-23,-4),(-10.8,-3)]:
    block(x,y,.75,1,1,1.55)

for x,y in [(6.83,-4.51),(-2.8,-9.64),(-25,10.37),(25,10)]:
    group('Potted_begonia')
    rod((x,y,.48),(x,y,.98),.23,'jade',16,.4)
    rod((x,y,.925),(x,y,.96),.414,'gold',16)
    rod((x,y,.964),(x,y,1.02),.42,'jade',16)
    rod((x,y,1.02),(x,y,1.032),.36,'soil',16)
    tree(x,y,1.025,.245,'plum')
    block(x,y,.79,.74,.74,.62)

zone('13 · 卷中细部')
M('ricePaper','#f0dfb5',.9);M('reedSilk','#d2aa6d');M('reedDark','#92704c')
# Raised blinds, woven screens and vermilion ribbon ties
for x,y,w in [(-20,4.5,12),(0,5,16),(20,4.5,12)]:
    group('Rolled_bamboo_blinds')
    m=5 if w==16 else 3
    for j in range(m):
        a=x-w/2+j*w/m+.17;b=a+w/m-.34
        for k in range(15):
            rod((a,y-.12,3.49-.019*k),(b,y-.12,3.49-.019*k),.0104,'reedSilk' if k%3 else 'reedDark',6)
        rod((a,y-.12,3.19),(b,y-.12,3.19),.077,'reedSilk',14)
        for u in (a+.38,b-.38):
            rod((u-.048,y-.12,3.19),(u+.048,y-.12,3.19),.083,'red',12)
            for s in (-1,1):beam((u,y-.2,3.24),(u+s*.04,y-.23,3.0+s*.045),.041,.016,'red')
        if x==20 and j!=1:
            for k in range(1,5):
                q=a+(b-a)*(k-.5)/4
                box((q,y+.081,2.41),((b-a)/4-.04,.012,1.94),'ricePaper')
    # rear paper, facing garden
    for i in range(m):
        cy=y+(8 if w==16 else 7)
        opening=(i==1 or (w==16 and i==3))
        hh=.89 if opening else 1.74
        box((x+w*((i+.5)/m-.5),cy+.014,3.37-hh*.5),(w/m-.245,.009,hh),'ricePaper')
        if opening:
            box((x+w*((i+.5)/m-.5),cy,2.49),(w/m-.222,.122,.063),'dark')
            box((x+w*((i+.5)/m-.5),cy-.03,1.605),(w/m-.205,.281,.061),'wood')
    if x==-20:
        for a in [x-1.91,x+1.91]:
            for z in [1.3,1.66,1.98,2.30,2.62,2.94,3.26]:ball((a,y-.197,z),(.029,.014,.054),'gold',9,5)
def vase(x,y):
    group('Lotus_stone_pedestal')
    p=[(0,.455),(.08,.446),(.115,.35),(.176,.315),(.3,.185),(.52,.146),(.616,.305),(.665,.348),(.702,.212),(.826,.203),(.976,.519),(1.12,.57),(1.145,.603)]
    for (a,r),(b,s) in zip(p,p[1:]):rod((x,y,a),(x,y,b),r,'stone',20,s)
    for k in range(16):
        t=tau*k/16
        ball((x+.435*cos(t),y+.435*sin(t),1),(.097,.097,.159),'stone',8,5)
    rod((x,y,1.145),(x,y,1.154),.51,'soil',20)
    rock(x,y,1.15,.495);block(x,y,1,.895,.895,2)
for xx in [-2,6]:vase(xx,-12.94)
# Hedge guards of the music terrace
for xx in [-6.6,10.33]:
    yy=-7.25
    garden(xx,yy,2.24,2.24)
    group('Guarded_plum');tree(xx,yy,.11,.92,'evergreen');block(xx,yy,.59,2.22,2.22,1.18)
    for j in range(4):
        def ln(u,d,z):
            return xx+u*cos(pi*j/2)-d*sin(pi*j/2),yy+u*sin(pi*j/2)+d*cos(pi*j/2),z
        for k in range(11):
            r=k/5-1;rod(ln(r,1,.13),ln(r*.76,.76,1.63),.019 if k%10 else .037,'red',6)
        for z in [.22,.42,1.36,1.49]:
            d=1-.24*(z-.13)/1.5;beam(ln(-d,d,z),ln(d,d,z),.048,.055,'red')
zone('02 · 弈棋与织绣')
needlework()
zone('13 · 卷中细部')
# Spring courtyard: pierced stone and basin catching blossoms
for x,y,z,r in [(-11.25,2.94,0,1.77),(13,1.05,0,1.64),(27,1.95,0,1.16)]:
    group('Celadon_rock' if x<0 else 'Upright_rock')
    box((x,y,.09),(2.31,1.88,.18),'stone');block(x,y,.2,2.1,1.71,.25);box((x,y,.19),(2.1,1.71,.043),'moss')
    rock(x,y,.199,r)
    if x<0:
        M('rockBlue','#485d75')
        for j in range(len(I)):
            if 'taihu' in I[j]:I[j]='rockBlue'
    block(x,y,r,2.08,1.62,r*2)
group('Fallen_blossom_basin',mass=6.1)
for a,b,c,d in [(.015,.094,.28,.31),(.094,.3,.31,.46),(.30,.331,.46,.49)]:rod((10.15,.62,a),(10.15,.62,b),c,'gold',32,d)
rod((10.15,.62,.33),(10.15,.62,.333),.435,'jade',32)
for i in range(42):
    t=rand.random()*tau;r=rand.uniform(.07,.371)
    ball((10.15+r*cos(t),.62+r*sin(t),.335+rand.random()*.005),(.025,.043,.004),'petal' if i%3 else 'paper',6,3)
# Side portal, ochre walls and carved stone railings
M('ochre','#c99e70')
group('Eastern_gate')
for y in (-4.0,-12.9):
    box((25.05,y,1.31),(.29,5.6,2.62),'ochre')
    block(25.05,y,1.31,.29,5.6,2.62)
    _covered_eaves(5.6,*_palace_axis(25.05,y-2.8,25.05,y+2.8)[1:],2.6,.45,.36,True)
    for z in (.28,2.38,2.52):box((25.05,y,z),(.33,5.6,.063),'jade')
for s in [-1,1]:
    y=-8.45+s*1.69
    rod((25.05,y,0),(25.05,y,4.34),.133,'red',12)
    block(25.05,y,2,.28,.28,4)
    for h in [.36,3.22,4.21]:rod((25.05,y,h),(25.05,y,h+.092),.146,'gold',12)
    ball((25.05,y,4.44),(.11,.11,.15),'gold',10,6)
    group('Gate_leaf',0,[25.05,y,s,1.22])
    for j in range(9):
        box((25.05,y-s*(.21+j*.16),1.5),(.112,.153,2.92),'red')
    for h in [.25,1.1,2.76]:box((25.05,y-s*.865,h),(.155,1.517,.113),'dark')
    group('Gate_beam')
for z,m in [(3.12,'red'),(3.25,'jade'),(3.37,'gold'),(3.45,'red')]:box((25.05,-8.45,z),(.31,3.98,.129),m)
for x,y,X,Y in [(12,-14,24,-14),(12,-3,12,-14),(12,-3,16.75,-3),(19.25,-3,24,-3),(24,-3,24,-6.93),(24,-10,24,-14)]:
    n=round(hypot(X-x,Y-y)/1.66)
    group('White_stone_fence')
    for i in range(n+1):
        u=x+(X-x)*i/n;v=y+(Y-y)*i/n
        for h,w,d in [(.17,.183,.34),(.59,.124,.69),(.95,.172,.084)]:box((u,v,h),(w,w,d),'stone')
        ball((u,v,1.098),(.09,.09,.129),'stone',10,5)
    for z in [.22,.352,.806]:beam((x,y,z),(X,Y,z),.081,.107,'stone')
    block((x+X)/2,(y+Y)/2,.461,abs(X-x)+.124,abs(Y-y)+.124,.93)

