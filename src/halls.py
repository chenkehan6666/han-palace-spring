# Hall frame, lattice and clay roof. Local metre coordinates; no 2D embellishment.
def hall(x,y,w,d,style):
    import math as trig
    H=w/2+1.30; D=d/2+1.30; K=H-D
    eave=4.18; rise=D*(.47,.42,.50)[style]; curl=(.76,.65,1.02)[style]
    def rot(a,b,z,i):
        u,v=((a,b),(-b,a),(-a,-b),(b,-a))[i]
        return x+u,y+v,z
    red,wood,teal,tile,tile2,gold,stone='red','dark','jade','tile','ridge','gold','stone'
    if style==1 and x<0:red=M('GreenLacquer','#325448',.44)
    if style==2:red=M('pinePaint','#394843',.49)
    if style != 1:
        tile=M('GlazedPan','#344f4d',rough=.44)
        tile2=M('GlazedCover','#56786e',rough=.39)
    def P(mat,v,f): mesh(v,f,mat)
    def B(a,b,z,l,r,h,m,i=0): box(rot(a,b,z,i),(l,r,h) if not i%2 else (r,l,h),m)
    def C(a,b,z,r,h,m): rod((a,b,z-h/2),(a,b,z+h/2),r,m,14)
    def strut(a,b,t,m): beam(a,b,t,t,m)
    group("Tiled_roof")
    def roof(a,r,i,h=0):
        # one common boundary profile for each corner, so hip tiles meet
        W=H if i%2==0 else D
        L=D if i%2==0 else H
        R=W-D
        flare=max(0,(abs(a)-R)/D)**3
        return rot(a,-(L-D+r*D),eave+rise*max(0,1-r)**1.42+curl*flare*r**1.45+h,i)
    def grid(mat,pts):
        n=len(pts[0]); f=[]
        for j in range(len(pts)-1):
            for i in range(n-1):
                k=j*n+i
                f.append((k,k+n,k+n+1,k+1))
        P(mat,[p for row in pts for p in row], f)
    for i in range(4):
        R=K if i%2==0 else 0
        W=D+R; L=H if i%2 else D
        # hips and broad tile pans
        for z,m in [(0,tile),(-.14,wood)]:
            grid(m,[[roof((R+D*t)*(a/12-1),t,i,z) for a in range(25)] 
                 for t in ([.002,.15,.3,.5,.7,.85,1] if z==0 else [1,.85,.7,.5,.3,.15,.002])])
        for za,zb,m in [(0,-.14,tile),(-.14,-.21,red),(-.21,-.235,gold)]:
            grid(m,[[roof(W*(a/24-1),1,i,t) for a in range(49)] for t in (za,zb)])
        # Each cap tile course starts at the ridge or the nearest hip.
        runs=round(W/.108)
        for j in range(runs):
            a=(j+.5)*2*W/runs-W
            stop=max(.001,(abs(a)-R)/D)
            rows=max(2,round((1-stop)*7))
            grid(tile2,[[roof(a+off,stop+(1-stop)*k/rows,i,ht) for off,ht in
                 [(-.064,-.014),(-.047,.05),(0,.069),(.047,.05),(.064,-.014)]] for k in range(rows+1)])
            # rolled tile ends
            q=roof(a,1,i)
            # Raised terracotta rosette attached to each course
            P(tile2,[rot(a+.071*trig.cos(t*trig.pi/4),-L,q[2]+.071*trig.sin(t*trig.pi/4),i)
               for t in range(8)]+[rot(a,-L-.03,q[2],i)],[(k,(k+1)%8,8) for k in range(8)])
            if j%2 and stop<.95:
                # projecting rafter under eave
                A=roof(a,max(.64,stop),i,-.23)
                end=roof(a,.995,i,-.25)
                strut(A,end,.094,teal)
        # corner ridge with a raised blade
        for k in range(12):
            t=k/12; u=t+1/12
            strut(roof(R+D*t,t,i,.068),roof(R+D*u,u,i,.068),.215,tile2)
            strut(roof(R+D*t,t,i,.187),roof(R+D*u,u,i,.187),.049,gold)
        A=roof(W,1,i,.08)
        peak=rot(W+.18,-L-.18,A[2]+.36,i)
        tip=rot(W+.18,-L-.18,A[2]+.61,i)
        strut(A,peak,.15,tile2)
        strut(peak,tip,.074,tile2)
        # At the lifted hip, a bronze bell and pierced diamond windcatcher.
        if style!=1:
            bx,by,bz=roof(W-.13,.976,i,-.15)
            C(bx,by,bz-.151,.01,.32,gold)
            rod((bx,by,bz-.44),(bx,by,bz-.294),.093,gold,10,.045)
            C(bx,by,bz-.444,.099,.022,gold)
            C(bx,by,bz-.49,.011,.112,wood)
            for s in (-1,1):
                for k in (-1,1):
                    strut((bx,by,bz-.646+k*.113),(bx+s*.075,by,bz-.646),.015,gold)
    roofZ=eave+rise
    for z,b,h,m in [(0,.30,.27,tile2),(.174,.34,.06,tile),(.216,.18,.04,gold)]:
        B(0,0,roofZ+z,2*K+.26,b,h,m)
    # outward-facing chiwen inspired silhouettes
    for side in (-1,1):
        profile=[(-.48,.13),(-.45,.32),(-.21,.47),(-.24,.58),(-.06,.6),(.03,.91),(.23,1.05),(.22,.88),(.14,.76),(.16,.59),(.32,.41),(.38,.49),(.46,.63),(.49,.48),(.46,.30),(.23,.09)]
        N=len(profile)
        P(tile2,[rot(side*(K+a),b*side,roofZ+z,0) for b in (.12,-.12) for a,z in profile],
          [tuple(range(N)),tuple(reversed(range(N,2*N)))]+[(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)])
        for s in [-1,1]:
            strut(rot(side*(K-.10),.123*s,roofZ+.45,0),rot(side*(K-.06),.123*s,roofZ+.49,0),.075,gold)
            strut(rot(side*(K+.28),.125*s,roofZ+.25,0),rot(side*(K+.08),.125*s,roofZ+.58,0),.041,teal)
    group('Coffered_frame')
    N=5 if w>13 else 3
    for j in range(N+1):
        a=w*(j/N-.5)
        # roof timbers visible from below
        B(a,0,4.03,.23,d+.21,.245,wood)
        for s in [-1,1]:
            peakZ=max(4.13,eave+rise*max(0,1-(abs(a)-K)/D)**1.42-.51) if abs(a)>K else roofZ-.51
            strut(rot(a,0,peakZ,0),rot(a,s*d*.50,4.08,0),.15,wood)
    # ceiling, ribbed with rectangular coffers
    B(0,0,4.16,w-.18,d-.18,.105,wood)
    for j in range(1,N*2):
        a=w*(j/(2*N)-.5)
        B(a,0,4.07,.09,d,.111,teal)
        B(a,0,4.00,.031,d,.025,gold)
    for j in range(1,4):
        b=d*(j/4-.5)
        B(0,b,4.06,w,.097,.106,teal)
        B(0,b,3.997,w,.035,.025,gold)
    if style==0:
        # Layered painted ceiling lozenges alternating with smaller blue fields
        for j in range(N*2):
            px=w*((j+.5)/(2*N)-.5)
            for f in range(4):
                py=d*((f+.5)/4-.5)
                B(px,py,4.107,w/(2*N)-.24,d/4-.20,.061,'blue')
                for s in (-1,1):
                    for t in (-1,1):
                        strut(rot(px+w/(4*N)*.72*s,py,4.069,0),rot(px,py+t*.72,4.069,0),.033,teal)
                        strut(rot(px+.224*s,py,4.057,0),rot(px,py+t*.33,4.057,0),.027,gold)
                C(x+px,y+py,4.036,.112,.096,red)
                C(x+px,y+py,3.995,.052,.036,gold)
    for i in range(4):
        group(('South_','East_','North_','West_')[i]+'bay')
        length=w if i%2==0 else d
        edge=-d/2 if i%2==0 else -w/2
        bays=N if i%2==0 else 2
        pitch=length/bays
        def bar(a,b,z,l,r,h,m):
            B(a,b,z,l,r,h,m,i)
        # Continuous painted frieze with bead mouldings
        for z,dep,ht,m in [(3.57,.227,.086,wood),(3.631,.253,.036,gold),(3.759,.236,.22,teal),(3.88,.249,.022,gold),(3.925,.285,.076,red),(4.087,.215,.248,teal)]:
            bar(0,edge,z,length+.17,dep,ht,m)
        for j in range(bays):
            a=length*(j/bays-.5)
            # Column base, drum, lacquered shaft and collars.
            foot=rot(a,edge,0,i)
            for z,h,r,m in [(.54,.12,.278,stone),(.62,.045,.238,stone),(.67,.067,.208,stone),(.711,.032,.211,gold),
                   (2.191,2.93,.162,red),(.894,.043,.176,wood),(.931,.023,.174,gold),(3.397,.036,.177,gold),(3.484,.137,.184,teal)]:
                C(foot[0],foot[1],z,r,h,m)
            # Stacked transverse and longitudinal bracket arms
            for z,r,l,h,m in [(3.549,.46,.46,.122,red),(3.658,.38,.61,.10,wood),(3.738,.64,.37,.09,red),
                      (3.826,.26,.87,.10,red),(3.898,.82,.23,.095,teal),(3.977,.188,1.14,.097,teal),
                      (4.043,1.04,.158,.111,red),(4.124,.169,1.49,.10,red)]:
                bar(a,edge,z,l,r,h,m)
            for s in (-1,1):
                bar(a+s*.46,edge,4.066,.216,.249,.092,gold)
                bar(a+s*.67,edge,4.197,.17,.204,.083,teal)
                bar(a,edge+s*.43,4.14,.23,.19,.082,gold)
            # Painted medallions repeating on both faces of the beam.
            mid=a+pitch/2
            for off in (-.124,.124):
                for side in (-1,1):
                    bar(mid+side*pitch*.233,edge+off,3.76,pitch*.222,.016,.041,gold)
                    for sg in (-1,1):
                        strut(rot(mid+.011*side,edge+off,3.768+.079*sg,i),rot(mid+.294*side,edge+off,3.768,i),.023,gold)
                bar(mid,edge+off,3.76,.115,.018,.084,red)
            if i==0 or style==2: continue
            # Rear timber dado and fine multilevel geometric lattice.
            # Side bays have a continuous 1.1 m passage either side of the center post.
            extent=pitch-.23 if i==2 else pitch-1.42
            center=mid if i==2 else mid+(-.59 if j==0 else .59)
            bar(center,edge,1.004,extent,.137,1.045,red)
            for z,m,t in [(.574,wood,.125),(1.492,wood,.094),(1.556,gold,.024),(1.62,red,.084),(3.425,red,.106),(3.342,gold,.022)]:
                bar(center,edge,z,extent+.041,.156,t,m)
            panels=max(2,round(extent/.97))
            unit=extent/panels
            for k in range(panels+1):
                pos=center-extent/2+k*unit
                bar(pos,edge,2.024,.071,.165,3.088,wood)
                if k==panels: break
                c=pos+unit/2
                for off in [-.073,.073]:
                    bar(c,edge+off,1.027,unit-.141,.035,.65,wood)
                    bar(c,edge+off*1.22,1.027,unit-.224,.014,.57,red)
                if i==2 and style in (0,1):
                    paint='red' if x>=0 else 'dark'
                    for h in (1.73,1.86,2.325,2.46,2.55,3.11,3.24):
                        bar(c,edge,h,unit-.052,.063,.024,paint)
                    for l in [-.38,-.24,.24,.38]:
                        bar(c+l*unit,edge,2.49,.023,.059,1.684,paint)
                    if x>0 or style==0:
                        for l in [-.12,0,.12]:
                            bar(c+l*unit,edge,2.49,.016,.047,1.687,paint)
                        for k1 in range(12):
                            bar(c,edge,1.705+k1*.142,unit-.06,.041,.013,paint)
                    else:
                        for off in [-.064,.064]:
                            for l in [-.32,.32]:
                                for zz in [1.8,3.18]:
                                    for q1 in (-1,1):
                                        strut(rot(c+l*unit-.087,edge+off,zz,i),rot(c+l*unit,edge+off,zz+q1*.089,i),.012,gold)
                                        strut(rot(c+l*unit+.087,edge+off,zz,i),rot(c+l*unit,edge+off,zz+q1*.089,i),.012,gold)
                    continue
                for h in (1.85,2.0,3.,3.15):
                    bar(c,edge,h,unit-.045,.06,.035,wood)
                for l in (-.3,-.165,.165,.30):
                    bar(c+l*unit,edge,2.5,.028,.056,1.7,wood)
                for side in (-1,1):
                    for sg in (-1,1):
                        strut(rot(c,edge,2.5+.50*sg,i),rot(c+(unit/2-.023)*side,edge,2.5,i),.034,wood)
                        strut(rot(c,edge,2.5+.27*sg,i),rot(c+unit*.273*side,edge,2.5,i),.025,gold)

