
_gPL=[M("leaf_begonia_ivory","#f6e2cf"),M("leaf_begonia_blush","#edb1a8"),M("leaf_begonia_rose","#d88280")]
_gLF=[M("leaf_laurel","#3c5635"),M("leaf_olive","#6b783b"),M("leaf_bud","#9c9d51")]
_gWILLOW=[_gLF[1],_gLF[2],M("leaf_willow","#7f923f"),M("leaf_fresh","#aeb75f")]
_gPINE=[M("leaf_pineDark","#1e392e"),M("leaf_pine","#304e39"),M("leaf_pineTip","#476343")]
_gBARK=M("wood_bark","#543f2e",rough=.88)
_gSTONE=M("rock_taihu","#777c77",rough=.79)
_gGOLD=M("leaf_pollen","#eeb155")

def _gmesh(points,faces,material):
    mesh(points,faces,material,smooth=material in (_gBARK,_gSTONE))

# Plum blossoms, trailing willows, pines, peonies and pierced limestone.
# Z-up, all geometry in metres, seed derived from planting coordinates.
from math import cos as _gc, sin as _gs, sqrt as _gsq, tau as _gt
from random import Random as _GR

def _gadd(a,b):
    return (a[0]+b[0],a[1]+b[1],a[2]+b[2])

def _gv(a,r,z=0):
    return r*_gc(a),r*_gs(a),z

def _gmove(p,a,r,z=0):
    return _gadd(p,_gv(a,r,z))

class _Garden:
    def __init__(self,x,y,z,s):
        self.o=x,y,z
        self.s=s
        self.r=_GR(int(193109*x+31237*y+120317*z+s*500))
        self.u=self.r.uniform
        self.buf={}
    def elem(self,m,v,f):
        vs,fs=self.buf.setdefault(m,([],[]))
        l=len(vs)
        vs.extend(v)
        fs.extend(tuple(k+l for k in face) for face in f)
    def stem(self,pts,widths,mat,n=5):
        v,f=[],[]
        a=self.u(0,6)
        ridges=[self.u(.87,1.14) for i in range(n)]
        for j,(p,r) in enumerate(zip(pts,widths)):
            u=pts[max(0,j-1)]
            w=pts[min(j+1,len(pts)-1)]
            x,y,z=[b-a for a,b in zip(u,w)]
            l=_gsq(x*x+y*y+z*z) or 1
            x,y,z=x/l,y/l,z/l
            if not j:
                # Pick a stable reference axis, then use parallel transport.
                X,Y,Z=(1.,0.,0.) if abs(x)<.8 else (0.,1.,0.)
            d=X*x+Y*y+Z*z
            X,Y,Z=X-d*x,Y-d*y,Z-d*z
            l=_gsq(X*X+Y*Y+Z*Z) or 1
            X,Y,Z=X/l,Y/l,Z/l
            A,B,C=y*Z-z*Y,z*X-x*Z,x*Y-y*X
            for i in range(n):
                t=i*_gt/n+a
                b,c=r*ridges[i]*_gc(t),r*ridges[i]*_gs(t)
                v.append(_gadd(p,(X*b+A*c,Y*b+B*c,Z*b+C*c)))
                if j:
                    h,k=j*n+i,j*n+(i+1)%n
                    f.append((h-n,k-n,k,h))
        f.append(tuple(range(len(v)-n,len(v))))
        self.elem(mat,v,f)
    def leaf(self,p,a,r,w,dz,m):
        b=_gmove(p,a,r*.49,dz*.39+r*.13)
        w*=self.u(.72,1.22)
        t=self.u(-.7,.7)*w
        self.elem(m,[p,_gmove(b,a-1.57,w,t),_gmove(p,a,r,dz),_gmove(b,a+1.57,w,-t)],[(0,1,2),(0,2,3)])

    def bloom(self,p,a,r,m,tilt=.4,n=5):
        # Slightly cupped petal whorl tilted toward the branch tip.
        h=self.u(.0,1.3)
        v=[p]
        f=[]
        for i in range(n):
            t=h+i*_gt/n
            k=r*self.u(.86,1.16)
            for j in [-.36,.0,.36]:
                k0=k;k*=.79 if j else 1
                b=_gc(t+j*_gt/n)*k
                c=_gs(t+j*_gt/n)*k
                v.append(_gadd(_gmove(p,a,b*_gc(tilt),-b*_gs(tilt)+k*self.u(.32,.63)),_gv(a+1.571,c)))
                k=k0
            f.append((0,3*i+1,3*i+2,3*i+3))
        self.elem(m,v,f)
    def flush(self):
        for m,(vs,fs) in self.buf.items():
            points=[(self.o[0]+x*self.s,self.o[1]+y*self.s,self.o[2]+z*self.s) for x,y,z in vs]
            _gmesh(points,fs,m)
            
def shrub(x,y,z,s):
    g=_Garden(x,y,z,s)
    u=g.u
    petals=g.r.choice([_gPL[0],_gPL[-1],_gPL[1]])
    phase=u(0,6)
    for i in range(15):
        a=phase+2.4*i
        r=.08+.34*(i/15)**.55
        h=u(.58,.8)-.24*r
        p=_gv(a,.18*r,-.03)
        m=_gv(a+.16,r*.77,h*.6)
        q=_gv(a,r,h)
        g.stem([p,m,q],[.008,.006,.003],_gLF[0],3)
        for j in range(6):
            t=.18+.13*j
            c=tuple((1-t)*a+t*b for a,b in zip(p,q))
            b=a+(-1)**j*u(.6,1.65)
            for k in [-1,0,1]:
                g.leaf(c,b+k*.43,u(.135,.24),.045,u(-.08,.15),g.r.choice(_gLF))
        if i%2==0:
            rr=u(.076,.108)
            b=u(.1,.94)
            for j,mat in enumerate([petals,g.r.choice(_gPL),_gPL[0],_gGOLD]):
                g.bloom(_gmove(q,a,0,.023*j),a,rr*(1-.26*j),mat,b,8)
    for i in range(15):
        t=phase+i*2.4
        p=_gv(t,u(.24,.57),-.01)
        for j in range(10):
            a=u(0,_gt)
            rr=u(.051,.251)
            hh=u(.085,.23)
            g.leaf(p,a,rr,u(.011,.028),hh,g.r.choice(_gLF))
    g.flush()

def tree(x,y,z,s,kind):
    g=_Garden(x,y,z,s)
    u=g.u
    a=u(0,_gt)
    pine=kind=='pine'
    willow=kind=='willow'
    bark=_gBARK
    old=.218 if pine else .192 if willow else .154
    # Buttresses lead into exposed roots at grade.
    for j in range(7):
        t=a+j*.89
        g.stem([_gv(t,.05,.48),_gv(t,.26,.087),_gv(t+.17,.47,.032),_gv(t+.12,u(.57,.93),-.052)],
               [old*.58,old*.58,old*.35,old*.07],bark,6)
    pts=[(0,0,-.09)]
    for i in range(1,12):
        b=a+_gs(i*.85)*1.6+u(-.25,.25)
        r=u(.08,.26) if i<4 else u(.05,.21)
        if i>=4:
            b+=2.6
        pts.append(_gmove(pts[-1],b,r,i*.425-pts[-1][2]))
    g.stem(pts,[old*k for k in [1.4,1,.86,.74,.68,.63,.58,.46,.38,.27,.18,.04]],bark,11)
    for j in range(13):
        base=pts[min(11,3+int(j*.70))]
        b=a+j*2.4+u(-.37,.37)
        L=u(1.62,2.21)*(1-.51*(j/12)**2)
        rise=(u(-.09,.39)+j*.025 if pine else u(1.58,2.32)*(1-j/17))
        if willow and j<4:rise+=.42
        m=_gmove(base,b+.11,L*.34,rise*.25)
        n=_gmove(base,b-.08,L*.68,rise*.78)
        q=_gmove(base,b,L,rise)
        g.stem([base,m,n,q],[old*.39*(1-j*.038),old*.264*(1-j*.033),.032,.013],bark,7)
        for k in range(4):
            p=(m,n,n,q)[k]
            h=b+(-1)**k*u(.54,1.34)
            length=u(.31,.73)
            v=_gmove(p,h+.34,length*.53,u(-.06,.18))
            w=_gmove(p,h,length,u(.10,.47))
            g.stem([p,v,w],[.024,.017,.007],bark,4)
            if willow:
                for l in range(2):
                    f=w if l else v
                    d=h+u(-.65,.65)
                    drop=min(f[2]-.3,u(.8,3.32))
                    def arc(t):
                        return _gmove(f,d,.42*_gs(2.29*t)+.05*_gs(7*t)+.26*t,.15*_gs(_gt*t)-drop*t)
                    g.stem([f,arc(.25),arc(.5),arc(.75),arc(1)],[.011,.009,.007,.005,.003],_gLF[1],3)
                    for ii in range(35):
                        ft=ii/35
                        g.leaf(arc(ft),d+2.4*ii,u(.075,.20),u(.009,.018),u(-.24,-.075),g.r.choice(_gWILLOW))
            elif pine:
                for l in range(4):
                    f=(w,v,w,w)[l]
                    d=h+u(-2,2)
                    c=_gmove(f,d,u(.05,.32),u(.05,.24))
                    g.stem([f,c],[.009,.003],bark,3)
                    if abs(x)>31 or y>18:
                        for ii in range(15):
                            t=d+2.4*ii
                            r=u(.09,.40)
                            g.leaf(c,t,r,u(.05,.108),.26-r*.66+u(-.06,.09),g.r.choice(_gPINE))
                        continue
                    for ii in range(14):
                        t=d+2.4*ii
                        r=u(.085,.342)
                        rise2=.198-r*.54+u(-.065,.067)
                        g.leaf(c,t,r,.023,rise2,g.r.choice(_gPINE))
                        p2=_gmove(c,t,.64*r,.68*rise2+.021)
                        for it in range(6):
                            aa=t+u(-1.63,1.63)
                            dx=u(.08,.234)
                            dz=u(-.053,.16)
                            twig_base=_gmove(p2,t,u(-.036,.063),u(-.032,.052))
                            p3=_gmove(twig_base,aa,dx,dz)
                            p4=_gmove(twig_base,aa+1.56,u(.012,.029),u(.011,.052))
                            g.elem(g.r.choice(_gPINE),[twig_base,p3,p4],[(0,1,2)])
            else:
                for l in range(3):
                    f=w if l else v
                    d=h+u(-1.8,1.8)
                    t=_gmove(f,d,u(.23,.58),u(.06,.5))
                    g.stem([f,t],[.012,.003],bark,3)
                    for ii in range(9):
                        u0=.08+ii*.11
                        c=tuple((1-u0)*a+u0*b for a,b in zip(f,t))
                        b0=d+2.4*ii
                        g.leaf(c,b0,u(.09,.174),.032,u(-.06,.11),g.r.choice(_gLF))
                        if kind=='evergreen' or (s>.5 and ii%3==0):
                            g.leaf(c,b0+1.35,u(.09,.182),.039,u(-.09,.066),g.r.choice(_gLF));continue
                        g.bloom(_gmove(c,b0+1,.04,.024),b0,u(.028,.052),g.r.choice(_gPL),u(.15,1.78))
    g.flush()


def rock(x,y,z,s):
    # Surface nets on a perforated limestone field. The cutouts run through
    # the rock and let the light through from either side of the courtyard.
    g=_Garden(x,y,z,s)
    u=g.u
    phase=u(0,6)
    a=u(-.57,.57)
    b=u(.72,1.14)
    k=u(-.20,.20)
    holes=[(-.14,.67,.13,.17),(.19,1.30,.13,.15),(-.22,1.64,.10,.11),(.29,.29,.11,.16)]
    holes=[(i+u(-.062,.062),j+u(-.04,.04),r,t) for i,j,r,t in holes]
    d=.073
    def F(p,q,h):
        xx=p-k*h-.106*_gs(h*6+phase)-.041*_gs(h*13)
        yy=q-.083*_gs(5*h+1.3*phase)
        radius=.48+.089*_gc(7*h+phase)+.062*_gc(16*h-2*phase)
        value=max(_gsq(xx*xx+yy*yy*1.95)-radius,
                  h-1.88+.33*xx+.113*_gc(18*xx+phase),-.18-h)
        for i,j,r,t in holes:
            value=max(value, (.99-_gsq(((xx-i)/r)**2+((h-j)/t)**2))*r)
        return value+.033*_gs(25*p+7*h)*_gc(23*h+3*q)+.042*_gc(17*q+5*h)*_gc(14*p+11*h+phase)+u(-.034,.034)
    # One interpolated vertex per sign-changing cell.
    row=41
    strides=[1,row,row*row]
    corners=[i+j*row+t*row*row for i in (0,1) for j in (0,1) for t in (0,1)]
    edges=[(i,i+k) for i in corners for k in strides if i+k in corners]
    V={}
    for iz in range(38):
        for iy in range(21):
            for ix in range(39):
                V[ix+row*(iy+row*iz)]=F((ix-19)*d,(iy-10)*d,(iz-5)*d)
    vs=[]; fs=[]; mp={}
    for iz in range(37):
        for iy in range(20):
            for ix in range(38):
                t=ix+row*(iy+row*iz)
                lo=V[t]<0
                if all((V[t+j]<0)==lo for j in corners):continue
                ss=[0,0,0]; n=0
                for l,r in edges:
                    L,R=V[t+l],V[t+r]
                    if (L<0)==(R<0):continue
                    frac=L/(L-R)
                    for i,j in enumerate(strides):
                        ss[i]+=(l//j)%row+(frac if r-l==j else 0)
                    n+=1
                if not n:continue
                X,Y,Z=[d*(i+j/n) for i,j in zip((ix-19,iy-10,iz-5),ss)]
                mp[t]=len(vs)
                vs.append((b*X*_gc(a)-Y*_gs(a),b*X*_gs(a)+Y*_gc(a),Z))
                for i,j in enumerate(strides):
                    if (V[t+j]<0)==lo:continue
                    aa,bb=strides[i-2],strides[i-1]
                    if all(q in mp for q in (t-aa,t-bb,t-aa-bb)):
                        f=(mp[t],mp[t-aa],mp[t-aa-bb],mp[t-bb])
                        fs.append(f if lo else f[::-1])
    g.elem(_gSTONE,vs,fs)
    g.flush()

