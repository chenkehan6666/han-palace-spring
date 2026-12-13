def frontpanels(x,y,W,pitch,bays):
    group('Folding_screens')
    box((x,y,.52),(pitch,.18,.08),'dark')
    for sign in (-1,1):
        for j in range(bays//2):
            cx=x+sign*(W-(j+.5)*pitch)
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
M('terrace','#e3daca')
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
        for j in range(5):
            t=p+j/n/5;v=t+1/n/10
            beam(a(t,.245),a(v,.535),.038,.04,'red');beam(a(v,.535),a(t+1/n/5,.245),.038,.04,'red')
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
zone('01 · 御沟与庭除')
slab(-12.5,0,37,36,0,'yard');slab(18.5,7.5,25,21,0,'yard')
slab(30,-10,2,14,0,'yard');slab(18.5,-17.5,25,1,0,'yard')
slab(17.5,-10,23,14,-1.05,'soil')
group('Water');mesh([(6,-17,-.25),(29,-17,-.25),(29,-3,-.25),(6,-3,-.25)],[(0,1,2,3)],'pond')
for x,y,w,d in [(5.9,-10,.34,14),(29.1,-10,.34,14),(17.5,-2.9,23,.34),(17.5,-17.1,23,.34)]:
    group('Canal_bank');box((x,y,-.55),(w,d,1.06),'basewall');box((x,y,.01),(w+.06,d+.06,.09),'stone')
for x,y,X,Y in [(-31,-18,31,-18),(-31,18,31,18),(-31,-18,-31,18),(31,-18,31,18)]:
    gardenwall(x,y,X,Y);block((x+X)/2,(y+Y)/2,1.6,abs(x-X)+.4,abs(y-Y)+.4,3.2)
for x,y,w,d,st,ft,nm in [(0,9,16,8,0,0,'02 · 写照'),(-20,8,12,7,1,3,'03 · 绣阁'),(20,8,12,7,1,1,'04 · 弈棋'),(17,-10,12,7,2,2,'05 · 琴榭')]:
    zone(nm);D=d/2;W=w/2;L=x-W-1;R=x+W+1;front=y-D-1.4;back=y+D+1
    slab(x,y-.2,w+2,d+2.4,.48,'terrace' if st!=2 else 'deck')
    group('Dais')
    if st==2:
        for xx in range(11,24,3):
            for yy in (-14,-10,-6):rod((xx,yy,-1.15),(xx,yy,.27),.22,'dark',12)
        for yy in (front+.24,back-.25):box((x,yy,.23),(14,.35,.23),'dark')
        rail(L+.15,front+.12,R-.15,front+.12)
        rail(R-.13,front+.12,R-.13,back-.12)
        for xx in (L+.13,):rail(xx,front+.12,xx,-11.65);rail(xx,-8.35,xx,back-.12)
        for xx in (L+.13,x+1.6):rail(xx,back-.12,xx+5.25,back-.12)
    else:
        box((x,y-.2,.08),(w+1.83,d+2.25,.48),'basewall')
        steps(x,front,4)
        for sign in (-1,1):rail(x+sign*2.2,front+.15,x+sign*(W+.83),front+.15)
        block(x,y+D,2,w,.19,3)
        for xx in [x-W,x+W]:
            for s in (-1,1):block(xx,y+s*(D+1.28)/2,2,.19,D-1.28,3)
    hall(x,y,w,d,st)
    bays=5 if w==16 else 3;pitch=w/bays
    if st!=2:frontpanels(x,y-D,W,pitch,bays)
    for i in range(bays+1):
        for yy in (y-D,y+D):block(x-W+pitch*i,yy,2,.34,.34,3.2)
    for s in (-1,1):
        block(x+s*W,y,2,.34,.34,3.2)
        lantern(x+s*(W-.62),y-D-.56,3.38)
        drape(x+s*W,y-D-.18,1.26,-s)
        if st!=2:door(x+s*(pitch*.5-.175),y-D,pitch*.5-.19,-s,1.18 if not st else .93)
    if 'furnish' in globals():furnish(x,y,ft)
zone('06 · 水廊')
slab(8,-10,4.05,3,.48,'deck');
for i in range(2):slab(5.78-i*.44,-10,.44,3,.32-i*.16,'stone')
for y in (-11.43,-8.57):rail(6,y,10,y)
slab(17,-4.25,3,2.5,.48,'deck')
for i in range(2):slab(17,-2.78+i*.44,3,.44,.32-i*.16,'stone')
for x in (15.6,18.4):rail(x,-5.5,x,-3)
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
pavement(-31,-18,6,18);pavement(6,-3,31,18)

def garden(x,y,w,d):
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
    for x,y,w,d,kind,s in [(-25,-3,6,7,'pine',1.39),(-13,-2,5,5,'plum',1.05),(-4,-10,5,6,'willow',1.37),(4,-5.3,3,4,'plum',1.12),(5,-14.7,1.8,3.2,'willow',1.24),(11,-.8,5,3.65,'willow',1.28),(25,-.9,5,3.4,'plum',1.2),(-5.8,1,3.9,2.8,'pine',.9),(28,13.9,4,5,'pine',1.27),(-26,14.9,5,4,'plum',1.24),(-10,14.8,4,4,'pine',1.08),(10.8,14.8,4,4,'plum',1.1),(-22,-9.5,6,3,'plum',1.04)]:
        garden(x,y,w,d)
        group('Spring_'+kind);tree(x,y,.1,s,kind);block(x,y,1,.47,.47,2)
        for i in range(4):
            u=x+rand.uniform(-.36,.36)*w;v=y+rand.uniform(-.36,.36)*d
            group('Peony');shrub(u,v,.11,rand.uniform(.58,1.14))
        group('Taihu');rock(x+.27*w,y+.14*d,.09,.65)
    for x,y,s in [(7,-6,1.4),(7.8,-5,.86),(7.2,-15,1.12),(26,-14,2),(25,-13,.84),(27,-12,1.4),(23,-4.3,1.14),(-23,-4,1.5),(-10.8,-3,.97)]:
        group('Lake_rock');rock(x,y,-.54 if x>6 else .03,s)
    for i in range(16):
        x=-35 if i<5 else 35 if i<10 else (i-13)*10
        y=(i%5-2)*8 if i<10 else 22
        group('Distant_pines');tree(x,y,-.6,rand.uniform(1.25,2.4),'pine')
M('leafLotus','#548658');M('leafLight','#91a855');M('petal','#f3b3ae')
group('Duckweed')
for x,y in [(8,-7),(8,-14),(25,-7),(26,-12),(22,-16.1),(14,-4.2)]:
    for i in range(45):
        a=x+rand.uniform(-1.4,1.4);b=y+rand.uniform(-.75,.75);r=rand.uniform(.04,.175)
        ball((a,b,-.236+rand.random()*.021),(r,r,.013),rand.choice(['leafLotus','leafLight']),8,2)
group('Scattered_petals')
for x,y in [(-13,-2),(4,-5.3),(25,-.9),(-22,-9.5)]:
    for i in range(165):
        a=x+rand.gauss(0,2.45);b=y+rand.gauss(0,2.45)
        if a>6 and b<-3:continue
        ball((a,b,.012),(.013,.034,.005),'petal',5,2)
zone('08 · 秋千')
group('Swing_frame')
for x in (-18.9,-16.1):
    for s in (-1,1):
        rod((x,-6+s*1.35,0),(x,-6,4.24),.105,'red',12,.079);block(x,-6+s*.9,1,.21,.7,2)
    rod((x,-6,4.1),(x,-6,4.36),.124,'gold',12)
rod((-19.36,-6,4.04),(-15.64,-6,4.04),.12,'red',12)
group('Swing',0,[-17.5,-6,0,0])
for x in (-18,-17):rod((x,-6,.65),(x,-6,4.04),.026,'silk',8)
box((-17.5,-6,.67),(1.28,.43,.085),'wood')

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
        for j in range(5):
            b=rad*rand.uniform(.65,1.18);u=x+rad*cos(j*1.4)*.68;v=y+rad*sin(j*1.4)*.68
            a=z+rand.uniform(-.98,1.55)
            vs=[(u,v,a+b*.65),(u,v,a-b*.43)]
            fs=[]
            for q in range(11):
                r0=b*rand.uniform(.61,1.3);t0=q*tau/11
                vs.append((u+r0*cos(t0),v+r0*sin(t0),a+rand.uniform(-.42,.44)))
                fs.extend([(0,2+q,2+(q+1)%11),(1,2+(q+1)%11,2+q)])
            mesh(vs,fs,mat,True)
zone('12 · 汀芷')
group('Reeds')
for x,y in [(6.3,-15),(21,-16.68),(26.2,-14.4),(27.8,-7),(14,-3.5),(7.1,-5.3)]:
    for i in range(93):
        a=x+rand.uniform(-.36,.36);b=y+rand.uniform(-.26,.26)
        h=rand.uniform(.14,.86);t=rand.uniform(0,tau);dx=.34*cos(t)*h;dy=.34*sin(t)*h
        mesh([(a-.015,b,-.36),(a+.015,b,-.36),(a+dx*.28+.022,b+dy*.3,h*.62-.27),(a+dx*.28-.022,b+dy*.3,h*.62-.27),(a+dx,b+dy,h-.25)],[(0,1,2,3),(3,2,4)],rand.choice(['grass','leafLotus','leafLight']))
for x,y in [(7,-6),(7.8,-5),(7.2,-15),(26,-14),(25,-13),(27,-12),(23,-4.3),(-23,-4),(-10.8,-3)]:
    block(x,y,.75,1,1,1.55)

for x,y in [(21.8,-7.38),(11.94,-12.71),(-25,10.37),(25,10)]:
    group('Potted_begonia')
    rod((x,y,.48),(x,y,.98),.23,'jade',16,.4)
    rod((x,y,.925),(x,y,.96),.414,'gold',16)
    rod((x,y,.964),(x,y,1.02),.42,'jade',16)
    rod((x,y,1.02),(x,y,1.032),.36,'soil',16)
    tree(x,y,1.025,.245,'plum')
    block(x,y,.79,.74,.74,.62)

