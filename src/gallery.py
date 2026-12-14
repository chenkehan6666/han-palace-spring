# Open-sided, timber covered walkway and pierced vermilion enclosure
def _palace_axis(x1,y1,x2,y2):
    import math
    L=math.hypot(x2-x1,y2-y1)
    assert L>0
    c=(x2-x1)/L; s=(y2-y1)/L; yaw=math.atan2(s,c)
    def at(a,b,h):
        return (x1+c*a-s*b,y1+s*a+c*b,h)
    def b(a,t,z,l,d,h,m):
        box(at(a,t,z),(l,d,h),m,(0,0,yaw))
    def line(p,q,w,m):
        beam(at(*p),at(*q),w,w,m)
    return L,at,b,line

def _covered_eaves(L,at,b,line,Z,R,H,wall):
    import math
    mat='tile'; cap='ridge'
    a0=-.15; a1=L+.15
    def curve(t): return Z+H*max(0,1-t)**1.36
    # Solid pitched roof, with eased profile toward edges.
    count=2 if wall else 5
    for sign in [-1,1]:
        for j in range(count):
            a=j/count; u=(j+1)/count
            v=[at(x,sign*R*t,curve(t)+z) for z in [0,-.12] for t in (a,u) for x in (a0,a1)]
            f=[(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,4,5,1)]
            mesh(v,f if sign==1 else [t[::-1] for t in f],mat)
        b(L/2,sign*(R-.036),Z-.104,L+.3,.073,.1,'dark')
        if not wall:
            b(L/2,sign*(R-.048),Z-.159,L+.30,.07,.025,'gold')
        N=max(1,round((L+.30)/.213))
        for j in range(N):
            x=a0+(L+.30)*(j+.5)/N
            v=[at(x+dx,sign*R*j/count,curve(j/count)+h)
                for j in range(count+1)
                for dx,h in [(-.059,-.012),(0,.059),(.059,-.012)]]
            f=[(i,i+1,i+4,i+3) for i in range(count*3) if i%3!=2]
            f.append((count*3,count*3+1,count*3+2))
            mesh(v,f if sign==1 else [t[::-1] for t in f],cap)
            if not wall and j%2==0:
                line((x,sign*1.07,curve(1.07/R)-.16),(x,sign*(R-.047),Z-.20),.085,'dark')
        if not wall:
            # closable gable ends, white infill and ridge purlin
            for xx in [.032,L-.032]:
                p=[at(xx,sign*R*t/count,curve(t/count)-.098) for t in range(count+1)]
                p.extend([at(xx,sign*R,Z-.164),at(xx,0,Z-.164)])
                mesh(p,[(j,j+1,len(p)-1) for j in range(len(p)-2)],'plaster')
    b(L/2,0,Z+H+.024,L+.4,.177,.15,cap)
    b(L/2,0,Z+H+.105,L+.45,.199,.057,mat)
    if not wall:
        b(L/2,0,Z-.20,L+.14,2.48,.09,'wood')
        for x,s in [(0,-1),(L,1)]:
            line((x,0,Z+H+.07),(x+s*.24,0,Z+H+.30),.099,'ridge')

def gallery(x1,y1,x2,y2):
    L,at,b,line=_palace_axis(x1,y1,x2,y2)
    group('Walkway_stone')
    b(L/2,0,.193,L,2.55,.40,'stone')
    b(L/2,0,.406,L,2.61,.054,'ridge')
    n=max(1,round(L/.89))
    for i in range(n):
        for k in [-1,0,1]:
            b((i+.5)*L/n,k*.864,.455,L/n-.004,.861,.05,'stone')
    half=(L-3)/2; n=max(1,round(half/3.6))
    pitch=(half-.225)/n
    starts=[.105+j*pitch for j in range(n+1)]
    runs=starts+[L-i for i in starts[::-1]]
    for sign in (-1,1):
        group('Walkway_vermilion')
        for j in [0,1]:
            b(L/2,sign*(1.30+.165+.33*j),.08*(2-j),3,.33,.16*(2-j),'stone')
            u,v,h=at(L/2,sign*(1.30+.165+.33*j),.16*(2-j))
            floor(u,v,h,3 if y1==y2 else .33,.33 if y1==y2 else 3)
        y=1.14*sign
        for z,t,h,m in [(3.21,.144,.055,'dark'),(3.249,.158,.023,'gold'),(3.334,.148,.15,'jade'),(3.428,.186,.047,'red')]:
            b(L/2,y,z,L+.14,t,h,m)
        for a in runs:
            for lo,hi,r,m in [(.48,.599,.167,'stone'),(.599,.64,.14,'dark'),(.64,.67,.127,'gold'),(.67,3.144,.112,'red'),(3.144,3.195,.126,'gold')]:
                rod(at(a,y,lo),at(a,y,hi),r,m,12)
            for z,dx,dy,m in [(3.2,.33,.34,'red'),(3.294,.217,.48,'jade'),(3.39,.559,.216,'red'),(3.478,.26,.71,'jade')]:
                b(a,y,z,dx,dy,.09,m)
            if sign==1:
                b(a,0,3.454,.151,2.81,.10,'dark')
        for a,c in zip(runs,runs[1:]):
            if a<L/2<c: continue
            y=1.11*sign
            mid=(a+c)/2; span=c-a
            for z,d,h,m in [(.639,.105,.096,'red'),(.749,.067,.028,'gold'),(1.04,.073,.045,'red'),(1.188,.128,.1,'red'),(1.251,.119,.032,'dark')]:
                b(mid,y,z,span-.141,d,h,m)
            steps=max(2,round(span/.52))
            for j in range(steps):
                l=a+j*span/steps; r=l+span/steps; k=(l+r)/2
                if j>0: b(l,y,.84,.066,.067,.71,'red')
                for sg in [-1,1]:
                    line((k,y,.75),(k+sg*(r-l)/2,y,.9),.032,'red')
                    line((k,y,1.031),(k+sg*(r-l)/2,y,.9),.032,'red')
                b(k,y,1.102,.036,.04,.129,'red')
            b(mid,y,3.33,.442,.165,.042,'gold')
    group('Walkway_tiles')
    _covered_eaves(L,at,b,line,3.732,1.782,.717,False)

def gardenwall(x1,y1,x2,y2):
    import math
    L,at,b,line=_palace_axis(x1,y1,x2,y2)
    group('Palace_boundary')
    b(L/2,0,.156,L,.485,.336,'ridge')
    b(L/2,0,.362,L,.513,.083,'stone')
    b(L/2,0,2.975,L,.462,.159,'dark')
    b(L/2,0,3.107,L,.569,.15,'ridge')
    b(L/2,0,2.887,L,.456,.089,'red')
    panes=max(1,round(L/5.0))
    pitch=L/panes
    for j in range(panes):
        mid=(j+.5)*pitch
        if j%2==1 or pitch<2.45:
            b(mid,0,1.623,pitch,.4,2.471,'red')
            continue
        # A true opening with nested diamond fretwork
        for z,h in [(.717,.646),(2.531,.661)]:
            b(mid,0,z,pitch,.4,h,'red')
        for sign in [-1,1]:
            b(mid+sign*(pitch+1.16)/4,0,1.62,(pitch-1.16)/2,.40,1.16,'red')
            b(mid+.56*sign,0,1.62,.126,.46,1.241,'stone')
            b(mid,0,1.62+sign*.56,1.034,.453,.122,'stone')
        for k in range(8):
            def p(i):
                return mid+.487*math.cos(math.pi*i/4),0,1.62+.487*math.sin(math.pi*i/4)
            for delta in [1,3]: line(p(k),p(k+delta),.039,'jade')
            X,_,Z=p(k)
            ratio=.51/max(abs(X-mid),abs(Z-1.62))
            line(p(k),(mid+ratio*(X-mid),0,1.62+ratio*(Z-1.62)),.048,'dark')
    _covered_eaves(L,at,b,line,3.165,.437,.123,True)

