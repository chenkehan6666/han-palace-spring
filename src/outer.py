# Beyond the first enclosure: scenery from the gallery, lake and raised viewpoints.
# Real exterior meshes, with enclosed masses where no interior is accessible.
def outer():
    import math as m
    zone('09 · 重楼复道')
    def eaves(x,y,w,d,z,h,fl,glaze):
        A=w*.5; B=d*.5; K=A-B
        pan='GlazedPan' if glaze else 'tile'
        cap='GlazedCover' if glaze else 'ridge'
        for i in range(4):
            S=0 if i%2 else K
            H=A if i%2 else B
            def P(q,t,r=0):
                l=H-B+t*B
                u,v=((q,-l),(l,q),(-q,l),(-l,-q))[i]
                return (x+u,y+v,z+h*max(0,1-t)**1.49 + fl*t*max(0,(abs(q)-S)/B)**3+r)
            def strip(a,c,material):
                n=len(a)
                mesh(a+c,[(j,n+j,n+j+1,j+1) for j in range(n-1)],material)
            def edge(t,r):
                return [P((j/7-1)*(S+t*B),t,r) for j in range(15)]
            for j in range(5):
                t=max(.002,j/5);u=(j+1)/5
                strip(edge(t,0),edge(u,0),pan)
                strip(edge(u,-.18),edge(t,-.18),'dark')
                beam(P(S+t*B,t,.093),P(S+u*B,u,.093),.206,.206,cap)
            strip(edge(1,0),edge(1,-.146),cap)
            strip(edge(1,-.146),edge(1,-.203),'gold')
            beam(P(S+B,1,.09),P(S+B+.145,1.055,.41),.128,.128,cap)
            # Crown of each tile, two facets, one run per channel
            runs=max(4,round((S+B)*5.68))
            for j in range(runs):
                a=(S+B)*(2*(j+.5)/runs-1)
                start=max(.002,(abs(a)-S)/B)
                def course(t):
                    return [P(a-.074,t,-.014),P(a,t,.073),P(a+.074,t,-.014)]
                n=max(1,round((1-start)*4))
                for k in range(n):
                    strip(course(start+(1-start)*k/n),course(start+(1-start)*(k+1)/n),cap)
        box((x,y,z+h+.059),(2*K+.24,.269,.258),cap)
        box((x,y,z+h+.21),(2*K+.35,.185,.048),'gold')
        for sign in (-1,1):
            beam((x+sign*(K-.12),y,z+h+.12),(x+sign*(K+.18),y,z+h+.69),.248,.28,cap)
    def building(x,y,w,d,levels,lacquer,first):
        group('Outer_court')
        box((x,y,(first-.8)/2),(w+1.65,d+1.55,first+.8),'basewall')
        box((x,y,first-.125),(w+2.1,d+1.94,.25),'stone')
        for j in range(3):
            box((x,y-d/2-1.21-j*.48,first*(3-j)/8),(4.35,.496,first*(3-j)/4),'stone')
        for level in range(levels):
            a=w-level*2.1;b=d-level*1.8
            z=first+level*4.63
            box((x,y,z+4.03),(a+.28,b+.28,.64),'dark')
            box((x,y,z+1.805),(a-1.58,b-1.58,3.63),'dark')
            box((x,y,z+.53),(a-1.36,b-1.36,1.055),'red')
            for h,dx,dz,mat in [(3.28,.2,.27,'jade'),(3.42,.28,.046,'gold'),(3.53,.412,.146,'red'),(3.69,.65,.215,'dark')]:
                box((x,y,z+h),(a+dx,b+dx,dz),mat)
            for i in range(4):
                W=b if i%2 else a
                L=a/2 if i%2 else b/2
                bays=max(2,round(W/3.3));pitch=W/bays
                def plank(X,Y,Z,u,v,h,mat):
                    p,q=((X,-Y),(Y,X),(-X,Y),(-Y,-X))[i]
                    box((x+p,y+q,z+Z),(v,u,h) if i%2 else (u,v,h),mat)
                for k in range(bays):
                    xpos=-W/2+k*pitch
                    plank(xpos,L,1.655,.302,.302,3.31,'red')
                    plank(xpos,L,3.136,.488,.488,.164,'gold')
                    plank(xpos,L,3.258,.704,.56,.12,'red')
                    plank(xpos,L,3.85,.716,.934,.26,'red')
                    plank(xpos,L,3.97,1.217,.517,.15,'jade')
                    plank(xpos,L,4.055,1.88,.302,.087,'dark')
                    for m0 in range(1,5):
                        px=xpos+pitch*m0/5
                        if -W/2+.745<px<W/2-.745:
                            plank(px,L-.777,2.046,.096,.08,1.97,'wood')
                if level:
                    plank(0,L+.253,.813,W+.55,.143,.143,'red')
                    plank(0,L+.253,.214,W+.55,.13,.16,'red')
                    for k in range(2*bays+1):
                        plank(-W/2+W*k/(2*bays),L+.253,.5,.105,.105,.989,'red')
            if level<levels-1:
                eaves(x,y,a+3.4,b+3.4,z+4.06,.85,.65,lacquer)
                box((x,y,z+4.19),(a-.87,b-.67,1.085),'dark')
                box((x,y,z+4.576),(a-.58,b-.32,.21),'red')
            else:
                eaves(x,y,a+3.1,b+3.1,z+4.092,b*.302+.58,.88,lacquer)
    for params in [(-45,12,10,9,2,True,1.56),(-45,-14,12,7,1,False,.83),
                   (-23,34,16,9,1,False,1.06),(3,35,20,11,2,True,1.82),
                   (29,34,12,8,1,True,.82),(45,-2,12,10,2,False,1.22)]:
        building(*params)
    group('Court_partitions')
    def passage(x,y,X,Y,walk=False):
        L=m.hypot(X-x,Y-y); c=(X-x)/L;s=(Y-y)/L
        def b(u,v,z,w,d,h,mat):
            box((x+c*u-s*v,y+s*u+c*v,z),(w,d,h),mat,(0,0,m.atan2(s,c)))
        h=3.91 if walk else 2.96
        if walk:
            b(L/2,0,-.162,L,2.62,1.29,'stone')
            steps=round(L/3.85)
            for k in range(steps+1):
                for sign in (-1,1):
                    b(L*k/steps,sign*1.108,1.97,.247,.247,3.18,'red')
                    b(L*k/steps,sign*1.108,3.45,.572,.532,.152,'gold')
            b(L/2,0,3.59,L+.31,2.69,.343,'jade')
        else:
            b(L/2,0,1.02,L,.405,3.82,'red')
            b(L/2,0,.12,L,.514,.54,'ridge')
        W=1.689 if walk else .475
        b(L/2,0,h-.092,L+.29,2*W,.234,'dark')
        for sign in (-1,1):
            p=(x,y,h+.359*W); q=(X,Y,h+.359*W)
            r=(X-sign*s*W,Y+sign*c*W,h);t=(x-sign*s*W,y+sign*c*W,h)
            mesh([p,q,r,t],[(0,1,2,3)] if sign==1 else [(3,2,1,0)],'tile')
            b(L/2,W*sign,h-.022,L,.096,.11,'ridge')
            if walk:
                for k in range(round(L/.36)):
                    a=k*.36+.15
                    beam((x+c*a,y+s*a,h+.36*W),(x+c*a-sign*s*W,y+s*a+sign*c*W,h),.113,.077,'ridge')
        b(L/2,0,h+.36*W,L+.18,.19,.14,'ridge')
        for a in (0,L):
            px=x+c*a;py=y+s*a
            mesh([(px+s*W,py-c*W,h),(px-s*W,py+c*W,h),(px,py,h+.36*W)],
                 [(0,1,2)] if a==L else [(2,1,0)],'dark')
    for p in [(-45,-10.3,-45,7.2,True),(-14.8,34,-7.33,34,True),
              (13.32,34,22.84,34,True),(45,3.2,45,24,True),
              (-55,-28,-55,44),(-55,44,55,44),(55,44,55,-28),
              (-55,-28,-24,-28),(-24,-28,-24,-18.4),(55,-28,33,-28),
              (-37,-27,-37,26),(-37,26,38,26),(38,26,38,-27)]:
        passage(*p)

