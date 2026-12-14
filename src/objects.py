# 依据故宫故画001038的登记题材创作，屏上花枝及器物纹饰为手工构形。
def furnish(x,y,style):
    rr=random.Random(107+style)
    D,G,W,P,J,T,R="dark","gold","wood","paper","porcelain","jade","red"
    def p(i,j,k): return x+i,y+j,.48+k
    def b(i,j,k,w,d,h,m): box(p(i,j,k),(w,d,h),m)
    def line(a,c,r,m): rod(p(*a),p(*c),r,m,6 if r<.018 else 12)
    def lathe(i,j,k,path,m,n=16):
        # Keep silhouettes round in the close cameras without over-tessellating beads.
        rmax=max(pt[0] for pt in path)
        n=max(n,72 if rmax>.105 else 56 if rmax>.054 else 36 if rmax>.027 else 24 if rmax>.016 else 16)
        vs=[p(i+r*math.cos(a*2*pi/n),j+r*math.sin(a*2*pi/n),k+z) for r,z in path for a in range(n)]
        fs=[(u+a,u+(a+1)%n,u+n+(a+1)%n,u+n+a) for u in range(0,len(vs)-n,n) for a in range(n)]
        if not (len(path)==2 and (m in ('gold','patinatedBronze','CeladonRim') or m=='celadon_glaze' and path[0][0]>.06)):
            fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
        mesh(vs,fs,m,True)
    def start(label,u,v,z,w,d,h,mass):
        group({'丝线轴':'Spool','棋笥':'WeiqiCaddy','绣墩':'SilkStool','执壶':'Ewer','青瓷茗盏':'CeladonCup'}[label],mass=mass)
    def end(): group("Inlay")
    # Contrasting vermilion frames, green insets and ivory edges after the scroll.
    satin=M("silk_oxblood","#a93832",.63)
    satin2=M("silk_indigo","#304353",.68)
    pale=M("silk_ochre","#cbac74",.76)
    bronze=M("patinatedBronze","#7c643a",.47,.63)
    cel=M("celadon_glaze","#bed3bc",.19)
    lg=M("lacquer_crimson","#ae2a20",.29)
    L=M("lacquer_green","#506d58",.43)
    inlay=M("ivory","#e8d9ab",.39)
    ebony=M("ebony","#241b17",.26)
    tea_liquid=M("tea_liquid","#613209",.14)
    def band(u,v,z,w,d,h,m,r=.02,e=.002):
        # Continuous rounded frame, with turned-over edge highlights.
        vv=[];ff=[]
        r=min(r,d*.48,w*.48);e=min(e,h*.33,r*.76)
        for k,(dz,t) in enumerate(((-h/2,e),(-h/2+e,0),(h/2-e,0),(h/2,e))):
            for q in range(4):
                for a in range(4):
                    yaw=q*pi*.5+a*pi/6
                    xx=u+(1 if q in (0,3) else -1)*(w*.5-r)+(r-t)*cos(yaw)
                    yy=v+(1 if q<2 else -1)*(d*.5-r)+(r-t)*sin(yaw)
                    vv.append(p(xx,yy,z+dz))
            if k:
                for i in range(16):
                    a=(k-1)*16+i;c=(k-1)*16+(i+1)%16
                    ff.append((a,c,c+16,a+16))
        mesh(vv,ff,m,True)
        mesh(vv,[tuple(reversed(range(16))),tuple(range(48,64))],m)
    def table(u,v,w,d,h,m):
        cupboard=w<1
        rim=(P,G,G,lg)[style] if w>2 else m
        field=(L,L,W,L)[style] if w>2 else ("blue" if style==2 else m)
        band(u,v,h-.037,w,d,.055,m,.033,.006)
        band(u,v,h-.010,w-.009,d-.009,.018,rim,.029,.003)
        band(u,v,h-.004,w-.087,d-.087,.008,field,.017,.001)
        band(u,v,h-.077,w-.065,d-.065,.027,D,.018)
        band(u,v,h-.098,w-.1,d-.1,.021,m,.017)
        band(u,v,h-.121,w-.059,d-.059,.025,m,.017)
        for side in [-1,1]:
            for i in [-1,1]:
                a=u+side*(w*.5-.074);c=v+i*(d*.5-.074)
                # Curved carved feet flare out to touch the floor.
                shape=[(.043,.002),(.049,.014),(.048,.033),(.037,.048),(.030,.074),(.029,.12),(.036,h-.212),(.049,h-.171),(.047,h-.106)]
                verts=[]
                for radius,H in shape:
                    q=(.019*max(0,1-H/.098)-.011*sin(H*pi/h))
                    for s,t in ((-1,-1),(1,-1),(1,1),(-1,1)):
                        verts.append(p(a+s*radius+q*side,c+t*radius+q*i,H))
                mesh(verts,[(j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k) for j in range(len(shape)-1) for k in range(4)]+[(3,2,1,0)],m)
                b(a,c,h-.16,.101,.101,.014,G)
                b(a+side*.014,c+i*.014,.037,.09,.09,.006,bronze)
                if not cupboard:
                    for dx,dy in ((side,0),(0,i)):
                        coords=[(0,0),(.29,0),(.285,-.023),(.179,-.05),(.133,-.095),(.087,-.115),(.059,-.177),(0,-.197)]
                        vv=[p(a-dx*l+dy*t,c-dy*l+dx*t,h-.127+q) for t in (-.021,.021) for l,q in coords]
                        mesh(vv,[tuple(range(8)),tuple(reversed(range(8,16)))]+[(j,(j+1)%8,8+(j+1)%8,8+j) for j in range(8)],m)
                        for off in (-.022,.022):
                            for j in range(2,7):
                                A,B=coords[j-1];C,E=coords[j]
                                line((a-dx*A+dy*off,c-dy*A+dx*off,h-.118+B),(a-dx*C+dy*off,c-dy*C+dx*off,h-.118+E),.0035,G)
            if not cupboard:
                b(u+side*(w/2-.082),v,h*.29,.036,d-.16,.043,m)
                b(u,v+side*(d/2-.057),h-.116,w-.182,.014,.007,G)
            if not cupboard:
                # Recessed waist, paired cloud spandrels and edge mouldings.
                Y=v+side*(d*.5-.048)
                for H,Ht,mat in [(h-.084,.005,bronze),(h-.126,.008,D),(h-.138,.006,m)]:
                    b(u,Y,H,w-.238,.013,Ht,mat)
                for j in [-1,1]:
                    X=u+j*(w*.5-.074)
                    rod(p(X,Y+side*.031,h-.151),p(X,Y+side*.034,h-.151),.008,bronze,8)
                    for i in range(7):
                        t=i*pi/6;t2=(i+1)*pi/6
                        def hook(a):return X-j*(.107+.042*cos(a)),Y-side*.003,h-.15-.022*sin(a)
                        line(hook(t),hook(t2),.0048,m)
                    for jh in [-1,1]:
                        rod(p(X+jh*.025,Y+side*.029,h-.046),p(X+jh*.025,Y+side*.033,h-.046),.0045,bronze,8)
                X=u+side*(w/2-.08)
                for s in [-1,1]:
                    line((X,v+s*(d/2-.095),h*.29),(X,v+s*(d/2-.255),h*.29+.131),.008,D)
    def stool(u,v):
        start("绣墩",u,v,.233,.5,.5,.466,5)
        if style in (0,1,3):
            # Lacquered barrel stool with a damask cushion and pierced side rails.
            lathe(u,v,0,[(.183,.004),(.201,.022),(.198,.046),(.175,.057),(.186,.077)],D,18)
            lathe(u,v,0,[(.186,.342),(.184,.376),(.231,.382),(.235,.401),(.225,.414)],D,18)
            for k in range(12):
                t=k*pi/6
                def a(z):
                    r=.166+.054*sin((z-.052)/.32*pi)
                    return u+r*cos(t),v+r*sin(t),z
                for j in range(5):
                    line(a(.056+.062*j),a(.118+.062*j),.018,D)
            lathe(u,v,0,[(.219,.404),(.229,.421),(.22,.446),(.175,.468),(.127,.462),(.025,.456)],satin,24)
            lathe(u,v,0,[(.229,.421),(.23,.428)],G,24)
            for H in [.12,.298]:lathe(u,v,0,[(.218,H),(.218,H+.011)],bronze,24)
        else:
            for k in [-1,1]:
                for s in [-1,1]:
                    line((u+.24*k,v+.149*s,.011),(u+.193*k,v+.103*s,.385),.023,D)
                    line((u+.211*k,v+.131*s,.292),(u+.158*k,v+.112*s,.37),.013,G)
            for k in [-1,1]:line((u+.211*k,v-.11,.211),(u+.211*k,v+.11,.211),.016,D)
            # Crescent seating on the dais.
            for H,dz,width,m in [(.38,.056,.17,D),(.416,.017,.174,G),(.444,.044,.169,satin)]:
                vv=[];ff=[]
                for j in range(17):
                    t=j/8-1
                    for c,a in ((-1,-1),(1,-1),(1,1),(-1,1)):
                        vv.append(p(u+t*.299,v+.102*t*t+c*width*(1-.34*t*t),H+dz*a/2+.033*t*t))
                    if j:
                        for k in range(4):
                            h=(j-1)*4+k;l=(j-1)*4+(k+1)%4
                            ff.append((h,l,l+4,h+4))
                mesh(vv,ff+[(0,1,2,3),(67,66,65,64)],m)
        end()
    def tube(points,radii,m,n=10,open_end=False):
        # Smooth swept profile in an upright XZ plane. The spout is hollow at its lip.
        vv=[];ff=[]
        for i,((X,Y,Z),r) in enumerate(zip(points,radii)):
            a=points[max(0,i-1)];c=points[min(len(points)-1,i+1)]
            yaw=math.atan2(c[2]-a[2],c[0]-a[0])
            for j in range(n):
                t=j*2*pi/n
                vv.append(p(X-r*sin(t)*sin(yaw),Y+r*cos(t),Z+r*sin(t)*cos(yaw)))
                if i:
                    k=(i-1)*n+j;h=(i-1)*n+(j+1)%n
                    ff.append((k,h,h+n,k+n))
        mesh(vv,ff,m,True)
        if not open_end:return
        n0=len(vv)-n;lip=vv[n0:];c=p(X,Y,Z)
        inside=[tuple(c[k]+(a[k]-c[k])*.68 for k in range(3)) for a in lip]
        low=[(a[0]-.013*cos(yaw),a[1],a[2]-.013*sin(yaw)) for a in inside]
        mesh(lip+inside,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],m)
        mesh(inside+low,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n,n*2))],ebony)
    def cup(u,v,z):
        start("青瓷茗盏",u,v,z+.043,.148,.148,.086,.22)
        lathe(u,v,z,[(.047,0),(.066,.002),(.093,.011),(.1,.017),(.098,.019),(.083,.015),(.058,.011),(.034,.01)],cel,32)
        lathe(u,v,z,[(.032,.01),(.033,.012),(.032,.022),(.039,.026),(.05,.037),(.059,.052),(.067,.078),(.072,.092),(.075,.095),(.074,.098),(.07,.098),(.064,.08),(.056,.055),(.043,.039),(.024,.035)],J,32)
        lathe(u,v,z,[(.058,.062),(.060,.066),(.0605,.067)],tea_liquid,32)
        lathe(u,v,z,[(.0751,.094),(.0745,.097)],bronze,32)
        lathe(u,v,z,[(.064,.067),(.065,.071)],cel,32)
        for i in range(3):
            t=5.23+i*.23
            ball(p(u+.053*cos(t),v+.053*sin(t),z+.067),(.0025,.003,.00065),pale,6,3)
        end()
    def tea(u,v,z):
        u+=.208;v-=.086
        group("TeaTray",mass=1.16)
        band(u,v,z+.009,.841,.562,.018,D,.046)
        band(u,v,z+.017,.886,.592,.011,bronze,.052)
        band(u,v,z+.022,.893,.608,.014,lg,.061)
        band(u,v,z+.028,.845,.56,.005,ebony,.047)
        # Empty setting on the lacquer, one moisture ring and two small spills.
        for k in range(17):
            a=2*pi*k/22
            t=2*pi*(k+1)/22
            line((u-.121+.067*cos(a),v-.17+.067*sin(a),z+.031),(u-.121+.067*cos(t),v-.17+.067*sin(t),z+.031),.00148,tea_liquid)
        for a,c in [(0,.17),(.023,.17),(.028,.16)]:
            ball(p(u+a,v+c,z+.031),(.005,.004,.0009),tea_liquid,6,3)
        z+=.034
        cup(u-.317,v-.125,z)
        cup(u+.319,v+.115,z)
        start("执壶",u,v,z+.152,.398,.23,.304,1.26)
        lathe(u,v,z,[(.058,0),(.064,.003),(.065,.012),(.062,.019),(.078,.031),(.092,.046),(.107,.075),(.115,.102),(.117,.128),(.113,.148),(.105,.168),(.088,.187),(.069,.207),(.054,.228),(.051,.242),(.053,.253),(.062,.258),(.064,.266)],J,36)
        lathe(u,v,z,[(.067,.265),(.067,.27),(.054,.274),(.037,.281),(.019,.288),(.012,.294),(.014,.301),(.02,.309),(.016,.315),(.009,.32)],cel,28)
        for rad,h,r2 in [(.063,.017,.064),(.057,.251,.059),(.068,.265,.067),(.018,.304,.02)]:
            lathe(u,v,z,[(rad,h),(r2,h+.003)],bronze,32)
        pts=[(u+a,v,z+c) for a,c in [(.079,.085),(.117,.099),(.135,.123),(.148,.151),(.154,.187),(.162,.215),(.173,.231),(.187,.24),(.199,.245)]]
        tube(pts,[.037,.032,.026,.021,.018,.014,.014,.016,.018],J,14,True)
        pts=[(u+a,v,z+c) for a,c in [(-.078,.078),(-.127,.101),(-.156,.12),(-.181,.149),(-.19,.173),(-.193,.202),(-.186,.225),(-.172,.239),(-.15,.247),(-.119,.248),(-.084,.24),(-.048,.233)]]
        tube(pts,[.018,.015,.014,.012,.012,.011,.011,.011,.012,.013,.014,.019],J,12)
        end()
    def vanity(u,v,z):
        # Keep tea away from the mirror. Bronze stemmed dou and a lidded compact.
        group('BronzeDou',mass=.57)
        a=u+.465;c=v+.155
        lathe(a,c,z,[(.079,.002),(.087,.008),(.084,.019),(.047,.045),(.022,.057),(.021,.127),(.035,.139),(.036,.148),(.046,.157),(.082,.163),(.111,.178),(.122,.207),(.125,.225),(.121,.229),(.112,.221),(.106,.197),(.077,.181)],bronze,32)
        lathe(a,c,z,[(.109,.175),(.116,.184)],G,32)
        lathe(a,c,z,[(.113,.207),(.093,.233),(.047,.244),(.023,.247),(.015,.259),(.018,.267),(.009,.272)],bronze,32)
        group('DressingDish',mass=.31)
        a=u-.421;c=v-.177
        lathe(a,c,z,[(.106,.001),(.116,.005),(.118,.018),(.137,.024),(.147,.046),(.147,.073),(.141,.078),(.134,.069),(.131,.049),(.112,.034)],J,32)
        for i in range(4):
            off=i*.018
            lathe(a+off-.025,c-.041+i*.023,z+.034,[(.039,.002*i),(.051,.006*i),(.037,.008*i)],(pale,satin,pale,satin)[i],16)
        group('JadeHairpins',mass=.078)
        for i in [-1,1]:
            a=u+.022;c=v-.179+i*.039
            rod(p(a-.134,c,z+.012),p(a+.144,c+.026*i,z+.015),.0021,bronze,8,.007)
            for k in range(6):
                t=k*pi/3
                ball(p(a+.149+.018*cos(t),c+.026*i+.018*sin(t),z+.014),(.013,.012,.012),cel if i==1 else inlay,8,4)
            ball(p(a+.149,c+.026*i,z+.022),(.013,.013,.011),G,8,4)
        group('LacquerPot',mass=.48)
        a=u+.508;c=v-.174
        lathe(a,c,z,[(.087,.002),(.108,.018),(.116,.043),(.115,.091),(.117,.106),(.094,.128),(.065,.137),(.031,.142)],lg,32)
        for rad,h in [(.112,.029),(.116,.084),(.023,.143)]:lathe(a,c,z,[(rad,h),(rad,h+.005)],G,26)
        lathe(a,c,z,[(.022,.145),(.016,.156),(.021,.164),(.015,.171)],cel,18)
        end()
    def byobu(u,v,w):
        b(u,v,1.32,w,.064,2.27,D)
        b(u,v,1.486,w-.235,.074,1.782,G)
        b(u,v,1.486,w-.266,.078,1.752,T)
        b(u,v,1.486,w-.433,.08,1.595,M("silk_screen","#f4e6c8",.82))
        for a in (-1,1):
            i=u+a*(w/2-.052)
            b(i,v,1.26,.104,.112,2.52,D)
            b(i,v,2.5,.107,.115,.065,G)
            b(i,v,.072,.16,.635,.144,D)
            b(i,v,.182,.145,.45,.08,D)
            b(i,v,.355,.132,.196,.27,D)
            b(i,v,.49,.146,.203,.023,G)
        for n in range(10):
            i=u+(n-4.5)*(w-.32)/10
            b(i,v,.39,(w-.4)/10,.085,.21,T)
            b(i,v,.39,.08,.098,.08,G)
        # Auspicious early plum in relief
        def brush(i,j,l,theta,k):
            xx=i+math.cos(theta)*l
            zz=j+math.sin(theta)*l
            if zz<.72 or zz>2.25 or abs(xx-u)>w*.5-.255: return
            line((i,v-.044,j),(xx,v-.044,zz),.004*k**1.23,D)
            if k>1:
                brush(xx,zz,.83*l,theta+rr.uniform(-.51,.55),k-1)
                brush(xx,zz,.68*l,theta+rr.choice([1,-1])*rr.uniform(.43,1.1),k-1)
            if k<=2:
                for a in range(5):
                    t=1.2566*a
                    line((xx+.019*math.cos(t),v-.05,zz+.019*math.sin(t)),(xx+.019*math.cos(t),v-.054,zz+.019*math.sin(t)),.015,R)
                line((xx,v-.047,zz),(xx,v-.057,zz),.012,G)
        # Thin bands of mineral colour between silk and plum relief.
        
        for k in range(2):
            verts=[]; faces=[]
            for n in range(49):
                t=n/48
                xx=u+(w-.454)*(t-.5)
                height=1.087+.115*sin(t*11+k*3)+.089*cos(t*21+k*3)+.073*cos(t*42+k)+rr.uniform(-.044,.044)-k*.147
                verts.extend([(xx,v-.041-k*.001,.691),(xx,v-.041-k*.001,max(.71,height))])
                if n: faces.append((n*2-2,n*2,n*2+1,n*2-1))
            mesh([p(*e) for e in verts],faces,M("Moonblue"+str(k),['#a1bfb0','#769b98'][k]))
        brush(u-w*.5+.219,.759,.482,.62,6)
        brush(u+w*.5-.219,1.895,.429,3.58,5)
    if style==0:
        group("PlumScreen",mass=51)
        byobu(.3,1.977,3.43)
    u=-1.83;v=-.135;z=.815
    group("LongDesk",mass=38)
    table(u,v,2.47,1.107,z,(R,D,W,R)[style])
    stool(u-.31,v-.934)
    stool(u+.378,v+.956)
    group("TeaDesk",mass=21)
    table(2.67,.34,1.57,.98,z,(D,D,lg,lg)[style])
    stool(2.74,-.667)
    z+=.006
    if style==3:vanity(2.67,.34,z)
    else:tea(2.67,.34,z)
    # Runner 
    b(u,v,.001,3.47,2.81,.002,M("silk_carpet"+str(style),("#2f4b59","#9a3825","#32786f","#2f4b59")[style],.91))
    for a in (-1,1):
        for n in range(35):
            xx=u+(n-17)*.095
            b(xx,v+a*1.26,.003,.063,.012,.003,G)
            b(xx+.027,v+a*1.226,.003,.012,.066,.003,G)
            b(xx+.058,v+a*1.201,.003,.066,.012,.003,G)
    for a in (-1,1):
        b(u,v+a*1.317,.003,3.38,.02,.004,G)
        b(u+a*1.687,v,.003,.02,2.65,.004,G)
    # In the portrait passage a small upright paper support faces the painter.
    if style==0:
        group("Handscroll",mass=1.2)
        easelCenter=u-.226
        for aa in [-1,1]:
            xx=easelCenter+.302*aa
            line((xx,v+.29,z+.02),(xx,v+.14,z+.93),.018,R)
            line((xx,v-.109,z+.01),(xx,v+.192,z+.595),.016,D)
            b(xx,v+.096,z+.012,.045,.465,.024,R)
        line((easelCenter-.36,v+.265,z+.147),(easelCenter+.36,v+.265,z+.147),.02,D)
        def easel(i,k,t=0):return p(easelCenter+i,v+.292-k*.165-t,z+k)
        for t,w,h,m in [(0,.34,.386,lg),(.004,.324,.366,G),(.006,.314,.356,P)]:
            mesh([easel(i,k,t) for i,k in ((-w,.514-h),(w,.514-h),(w,.514+h),(-w,.514+h))],[(0,1,2,3)],m)
        # A willow and a rock in dry brush along the lower bank, leaving
        # the upper silk open for a sitter. Each mark tapers on the sloping silk.
        wash=M("TeaInk","#766f52",.92)
        bluewash=M("ThinMineralWash","#96aa9c",.9)
        lightwash=M("ThinInk","#ada78a",.92)
        dense=M("HeavyInk","#44362d",.86)
        def mark(points,width,m,t):
            vv=[];ff=[]
            for j,(a,k) in enumerate(points):
                i=j/(len(points)-1)
                A,C=points[max(0,j-1)];B,E=points[min(len(points)-1,j+1)]
                yaw=math.atan2(E-C,B-A)
                h=width*(.15+.85*(1-i)**.68)
                vv.extend([easel(a+s*h*sin(yaw),k-s*h*cos(yaw),t) for s in (-1,1)])
                if j:ff.append((2*j-2,2*j-1,2*j+1,2*j))
            mesh(vv,ff,m)
        for h,col in [(0,bluewash),(1,wash)]:
            vv=[];ff=[]
            for i in range(70):
                a=i/69
                k=.265+(.05*cos(a*13)+.044*sin(a*22)+.032*sin(29*a+h)+.014*sin(73*a))*max(0,1-1.03*a)+rr.uniform(-.006,.006)-h*.052
                k=.197+(k-.197)*min(1,23*a,20-20*a)
                vv.extend([easel(-.263+.53*a,.193,.0068+h*.00024),easel(-.263+.53*a,max(.195,k),.0068+h*.00024)])
                if i:ff.append((i*2-2,i*2,i*2+1,i*2-1))
            mesh(vv,ff,col)
        mark([(-.212,.214),(-.195,.313),(-.153,.356),(-.147,.416),(-.164,.464),(-.159,.52),(-.102,.6),(-.087,.674)],.013,dense,.008)
        mark([(-.194,.24),(-.184,.308),(-.144,.355),(-.145,.42),(-.158,.466),(-.147,.53)],.004,lightwash,.0083)
        for a,k,sg,ht in [(-.087,.674,-1,.25),(-.102,.60,1,.27),(-.144,.455,1,.16),(-.173,.498,-1,.13)]:
            w=rr.uniform(.077,.119) if sg>0 else .075
            mark([(a,k),(a+w*sg*.53,k+.037),(a+w*sg,k+.061)],.004,dense,.0086)
            for j in range(5):
                o=rr.uniform(.46,1.4)
                X=a+w*sg*o;Z=k+.057*o;h=rr.uniform(.55,1.21)*ht
                def f(t):return X+.036*sg*sin(t*pi*.79)+.016*t,Z-h*t
                mark([f(t/10) for t in range(11)],.00167,wash,.00875)
                for i in range(9):
                    t=(i+.24)/9
                    A,C=f(t)
                    shift=.014*(-1)**i
                    mark([(A,C),(A+shift,C-.006),(A+shift*1.4,C-.015)],.0028,rr.choice([wash,lightwash,bluewash]),.0092)
        for i in range(22):
            a=rr.uniform(-.06,.205);k=rr.uniform(.174,.229)
            mark([(a,k),(a+.017,k+.001),(a+rr.uniform(.024,.049),k-.001)],.00147,wash,.0094)
        # Two small irregular registration seals.
        for a,k in [(.229,.719),(.229,.671)]:
            mesh([easel(a+i*.017,k+j*.018,.01) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],lg)
            for i in [-1,0,1]:
                mark([(a+i*.009-.003,k+.013),(a+i*.009+.003,k+.013),(a+i*.009+.003,k-.012),(a+i*.009-.003,k-.012)],.00215,P,.0106)
        group('InkStone',mass=.73)
        band(u-.737,v-.297,z+.018,.31,.19,.036,ebony,.059,.004)
        lathe(u-.802,v-.297,z+.036,[(.076,0),(.079,.018),(.073,.025),(.061,.023),(.052,.005)],"ink",24)
        lathe(u-.802,v-.297,z+.042,[(.059,0),(.059,.005)],M('InkPool','#0e0c0a',.125),24)
        for i in range(3):b(u-.646+i*.016,v-.297,z+.039,.005,.111,.004,G)
        group("WaterPourer",mass=.43)
        lathe(u-.91,v+.16,z,[(.067,0),(.071,.004),(.071,.015),(.1,.04),(.113,.065),(.121,.091),(.119,.109),(.117,.122),(.122,.128),(.121,.13),(.117,.132),(.112,.132),(.108,.131),(.103,.108),(.108,.086),(.084,.038)],cel,26)
        for radius,level in ((.121,.129),(.070,.009)):
            lathe(u-.91,v+.16,z,[(radius+.0012,level-.001),(radius+.001,level+.001)],bronze)
        lathe(u-.91,v+.16,z+.074,[(.099,0),(.109,.013),(.106,.014),(.101,.0125),(.087,.0123)],M("Washwater","#597169",.14),24)
        for ii in range(7):
            a=2.54+ii*.10
            ball(p(u-.91+.097*cos(a),v+.16+.097*sin(a),z+.087),(.0028,.0016,.0007),cel,10,4)
        group("Brushcloth",mass=.064)
        def clothpt(i,j,off=0):
            a=(i/24-.5);c=(j/9-.5)
            g=.009*sin(a*14+.5*c)+.005*cos(a*43-c)+.004*sin(87*a+3*c)
            return p(u-.099+.568*a+.004*sin(11*c),v-.328+.19*c+.003*sin(24*a),z+.022+g*.75+.003*cos(16*c)+off)
        for layer in [0,-.005,-.01]:
            mesh([clothpt(i,j,layer) for j in range(10) for i in range(25)],[(j*25+i,j*25+i+1,j*25+i+26,j*25+i+25) for j in range(9) for i in range(24)],P,True)
        for i in [1,1.52,2,22.7]:
            for j in range(9):rod(clothpt(i,j,.001),clothpt(i,j+1,.001),.0017,L,5)
        for i,m in [(9,lightwash),(11,wash),(15,bluewash),(16,lightwash)]:
            for k in range(3):rod(clothpt(i+.44*k,4+k*.65,.0014),clothpt(i+.44*k+1,4.6+k*.65,.0014),.0036,m,5)
        for i,m in enumerate([M('Cinnabar','#a53a2c',.27),M('MineralGreen','#2d6958',.34),M('Gamboge','#ca8422',.24)]):
            group("Pigments",mass=.24)
            xx=u+.665+(.015,-.021,.009)[i];yy=v+.24-i*.235+(0,.006,.015)[i]
            lathe(xx,yy,z,[(.036,0),(.043,0),(.044,.004),(.043,.007),(.056,.009),(.069,.014),(.084,.023),(.091,.031),(.096,.04),(.095,.0416),(.093,.042),(.091,.041),(.086,.034),(.080,.029),(.066,.021),(.049,.017),(.032,.016)],J,72)
            lathe(xx,yy,z,[(.0939,.036),(.095,.0381)],M('CeladonRim','#809a87',.26),72)
            H=(.0284,.0256,.0302)[i];R0=.08+(H-.029)*1.55
            lathe(xx,yy,z,[(R0-.008,H-.004),(R0+.001,H+.0011),(R0-.001,H+.00056),(R0-.005,H+.00007),(.063,H),(.035,H)],m,72)
            # Flat ribbons represent partially dissolved colour along three wet brush sweeps.
            stain=M('WashEdge'+str(i),['#843625','#235649','#b17425'][i],.32)
            milk=M('WashLight'+str(i),['#bd5744','#477966','#d19838'][i],.30)
            for n in range(9):
                pts=[];a0=i*1.83+n*2.41
                for j in range(33):
                    f=j/32;a=a0+(.54+.31*(n%5))*f
                    r=(.056-.0056*n)+.009*cos(a*1.94+n)+.002*sin(10*f)
                    gap=(.00023+.0016*(n%4==0))*sin(pi*f)**.72
                    for q in (-1,1):pts.append(p(xx+(r+q*gap)*cos(a),yy+(r+q*gap)*sin(a),z+H+.00011+.000009*n))
                mesh(pts,[(s,s+1,s+3,s+2) for s in range(0,64,2)],milk if n%3==1 else stain)
            for n in range(31):
                a=n*2.39996+i;r=.068*abs(sin(n*8.38));k=.00037+.00066*(1+cos(n*3.2))
                ball(p(xx+r*cos(a),yy+r*sin(a),z+H+.00009),(1.3*k,k,.00019),stain,6,3)
        for i in range(3):
            group("Brush",mass=.065)
            xx=u+.938+i*.06
            vv0=v;v=vv0+(.012,-.08,.047)[i]
            line((xx,v-.299,z+.013),(xx,v+.144,z+.013),.011,W)
            line((xx,v+.144,z+.013),(xx,v+.174,z+.013),.012,ebony)
            line((xx,v+.17,z+.013),(xx,v+.18,z+.013),.013,G)
            rod(p(xx,v+.178,z+.013),p(xx,v+.231,z+.013),.012,P,10,.006)
            rod(p(xx,v+.23,z+.013),p(xx,v+.249,z+.013),.006,"ink",10,.001)
            for j in range(3):line((xx,v-.299+j*.018,z+.013),(xx,v-.29+j*.018,z+.013),.0115,ebony)
            v=vv0
    if style==1:
        group("BoardAndGame",mass=8)
        band(u,v,z+.043,.832,.832,.086,lg,.012,.004)
        band(u,v,z+.087,.819,.819,.012,G,.012)
        band(u,v,z+.095,.782,.782,.01,M("lacquer_board","#c89e63",.47),.011)
        for i in (-1,1):
            for j in (-1,1):
                for a in range(4):
                    b(u+i*(.396-a*.026),v+j*.398,z+.096,.017,.009,.009,G)
        for i in [-6,0,6]:
            for j in [-6,0,6]:lathe(u+i*.04,v+j*.04,z+.101,[(.0055,0),(.0055,.002)],ebony,12)
        for i in range(19):
            b(u,v+(i-9)*.04,z+.101,.722,.002,.002,D)
            b(u+(i-9)*.04,v,z+.101,.002,.722,.002,D)
        # A legal-looking interrupted position with both corners and a centre fight.
        black=[(3,3),(4,5),(3,5),(2,4),(5,5),(5,4),(6,3),(12,2),(13,2),(14,3),(16,3),(16,4),(15,6),(14,15),(13,15),(13,14),(12,14),(15,12),(14,11),(15,10),(3,14),(3,15),(5,14),(6,13),(6,12),(7,11),(8,9),(9,9),(9,8),(11,7)]
        white=[(2,3),(3,2),(4,2),(4,3),(4,4),(5,3),(6,2),(10,3),(12,3),(13,3),(14,4),(15,4),(15,5),(16,5),(16,6),(15,14),(14,14),(14,13),(13,13),(14,12),(13,11),(4,14),(4,15),(4,13),(3,13),(5,13),(5,12),(6,11),(7,10),(8,10)]
        for stones,col in ((black,ebony),(white,inlay)):
            for k,n in stones:
                group("GoStone_black" if col==ebony else "GoStone_white",mass=.004)
                X=u+(k-9)*.04;Y=v+(n-9)*.04
                lathe(X,Y,z+.103,[(.011,0),(.017,.002),(.0189,.006),(.017,.010),(.011,.013),(.003,.014)],col,16)
        for a in [-1,1]:
            xx=u+a*.691;yy=v+a*.184
            start("棋笥",xx,yy,z+.083,.266,.266,.166,.5)
            lathe(xx,yy,z,[(.069,0),(.078,.006),(.106,.023),(.127,.05),(.135,.079),(.131,.101),(.122,.124),(.111,.133),(.105,.136),(.099,.132),(.113,.111),(.118,.077),(.113,.053),(.086,.026),(.041,.022)],D,32)
            lathe(xx,yy,z,[(.111,.132),(.108,.137)],G,32)
            lathe(xx,yy,z,[(.115,.078),(.114,.09)],ebony if a<0 else inlay,24)
            for j in range(2):
                for i in range(7 if j else 12):
                    th=i*2*pi/(7 if j else 12)+.16*j
                    A=xx+(.093-.047*j)*cos(th);B=yy+(.093-.047*j)*sin(th)
                    ball(p(A,B,z+.095+.009*j+rr.uniform(0,.003)),(.021,.018,.009),ebony if a<0 else inlay,8,4)
            end()
            group('CaddyLid',mass=.12)
            xx+=a*.119;yy-=a*.378
            lathe(xx,yy,z,[(.053,.002),(.098,.008),(.122,.023),(.128,.041),(.124,.055),(.112,.055),(.107,.036),(.087,.023),(.046,.015)],D,28)
            lathe(xx,yy,z,[(.128,.04),(.127,.043)],G,28)
            for i in range(3):
                ball(p(xx+(i-1)*.044,yy+.016*(i%2),z+.029),(.019,.019,.008),inlay if a<0 else ebony,9,4)
    if style==2:
        group("Guqin",mass=2.1)
        # Waist, shoulders and the slightly convex lacquer soundboard.
        contour=[(-.672,.071),(-.657,.079),(-.614,.078),(-.585,.061),(-.536,.062),(-.508,.082),(-.278,.092),(-.223,.077),(-.174,.078),(-.134,.098),(.285,.111),(.358,.123),(.415,.124),(.472,.093),(.521,.094),(.548,.116),(.613,.116),(.647,.104)]
        vs=[];fs=[]
        for i,(a,r) in enumerate(contour):
            for t in range(36):
                k=t*pi/18
                vs.append(p(u+a,v+r*cos(k),z+.057+(.043 if t<19 else .023)*sin(k)))
            if i:
                for t in range(36):
                    l=(i-1)*36+t;h=(i-1)*36+(t+1)%36
                    fs.append((l,h,h+36,l+36))
        mesh(vs,fs,M("QinLacquer","#301612",.24),True)
        mesh(vs,[tuple(reversed(range(36))),tuple(range(len(vs)-36,len(vs)))],D)
        for sign in (-1,1):
            for (a,r),(c,t) in zip(contour,contour[1:]):
                line((u+a,v+sign*r,z+.057),(u+c,v+sign*t,z+.057),.00088,bronze)
        for a in [-.548,.54]:
            for q in [-.043,.043]:lathe(u+a,v+q,z,[(.016,.003),(.019,.013),(.012,.042)],G,10)
        for a in [-.626,.594]:
            b(u+a,v,z+.101,.016,.17,.019,D)
            b(u+a,v,z+.113,.013,.17,.005,G)
        qstring=M("TwistedSilk","#ead7ac",.49)
        for a in range(7):
            dy=(a-3)*.023;th=.00148-a*.000098
            line((u-.626,v+(a-3)*.018,z+.116),(u+.594,v+dy,z+.116),th,qstring)
            line((u+.594,v+dy,z+.116),(u+.621,v+dy,z+.102),th,qstring)
            line((u-.626,v+(a-3)*.018,z+.116),(u-.665,v+(a-3)*.018,z+.069),th,qstring)
            lathe(u+.621,v+dy,z,[(.007,.085),(.008,.099),(.006,.103),(.004,.104)],bronze)
            for j in range(3):
                ball(p(u+.618+.0013*j,v+dy,z+.1032-j*.0004),(.001,.0034,.001),qstring,8,4)
        for a in [1/8,1/6,1/5,1/4,1/3,2/5,1/2,3/5,2/3,3/4,4/5,5/6,7/8]:
            X=-.626+1.22*a
            width=next((r+(t-r)*(X-b0)/(b1-b0) for (b0,r),(b1,t) in zip(contour,contour[1:]) if b0<=X<=b1),.092)
            k=.066+.005*a;h=.057+.043*sqrt(max(0,1-(k/width)**2))
            ball(p(u+X,v+k,z+h),(.0065,.0065,.0025),M('Nacre','#faeaca',.247,.15),16,6)
        cup(u+.92,v-.231,z)
        # Four-string pipa with turned pegs and raised frets.
        group("Pipa",mass=1.65)
        vv=[];ff=[]
        for i,(a,w) in enumerate([(-.515,.06),(-.48,.124),(-.396,.176),(-.285,.192),(-.172,.169),(-.062,.119),(.042,.065),(.131,.041),(.327,.03),(.386,.041),(.466,.03)]):
            for j in range(32):
                t=j*pi/16
                vv.append(p(u+a,v+.319+cos(t)*w,z+.104+min(.52*w,.096)*sin(t)*(.08 if j<17 else 1)))
            if i:
                for j in range(32):
                    h=(i-1)*32+j;k=(i-1)*32+(j+1)%32
                    ff.append((h,k,k+32,h+32))
        mesh(vv,[f for i,f in enumerate(ff) if i%32<16],M("lacquer_pipa","#bd8343",.34),True)
        mesh(vv,[f for i,f in enumerate(ff) if i%32>=16]+[tuple(range(32)),tuple(range(len(vv)-32,len(vv)))],D,True)
        for i in range(11):
            # Successively narrower, tapered frets.
            a=u-.157+.041*i
            width=.064+.087*max(0,1-i/6)
            b(a,v+.319,z+.119,.012,width,.012,ebony)
            b(a,v+.319,z+.128,.009,width,.009,inlay)
        for a in [-.357,.298]:
            band(u+a,v+.319,z+.122,.027,.126,.024,ebony,.009)
            b(u+a,v+.319,z+.135,.012,.103,.005,inlay)
        # Twin crescent openings and an ivory rosette on the soundboard.
        for s in [-1,1]:
            vv=[]
            for j in range(16):
                t=j/15
                for w in (.008,.027):
                    X=u-.32+t*.163;Y=v+.319+s*(.101+w*sin(pi*t))
                    vv.append(p(X,Y,z+.114))
            mesh(vv,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(15)],ebony)
        # Inlaid petals on the shallowly arched belly of the lute.
        for j in range(12):
            t=j*pi/6;vv=[]
            for k in range(13):
                q=k/12;r=.008+.037*q
                for s in (-1,1):
                    l=.0056*sin(pi*q)**.68*s;rx=r*cos(t)-l*sin(t);ry=r*sin(t)+l*cos(t)
                    vv.append(p(u-.424+rx,v+.319+ry,z+.1108+rx*.027-.16*ry*ry))
            mesh(vv,[(n,n+1,n+3,n+2) for n in range(0,24,2)],inlay if j%2 else G)
        ball(p(u-.424,v+.319,z+.1107),(.008,.008,.0016),lg,20,5)
        for sg in (-1,1):
            for a0 in [0,.0028]:
                path=[(-.506,.064),(-.48,.119),(-.396,.17),(-.285,.186),(-.172,.163),(-.062,.113),(.042,.059),(.131,.036),(.327,.025),(.386,.035),(.46,.026)]
                for (a,k),(t,h) in zip(path,path[1:]):
                    line((u+a,v+.319+sg*(k-a0),z+.1068),(u+t,v+.319+sg*(h-a0),z+.1068),.00083,bronze if a0 else G)
        for i in range(4):
            a=(i-1.5)*.017;c=(i-1.5)*.012
            line((u-.352,v+.319+a,z+.142),(u+.298,v+.319+c,z+.142),.00148,P)
            line((u-.352,v+.319+a,z+.142),(u-.372,v+.319+a,z+.121),.00154,P)
            ball(p(u-.37,v+.319+a,z+.121),(.005,.006,.007),inlay,8,4)
            q=.321+i*.037;side=(-1)**i
            line((u+.298,v+.319+c,z+.142),(u+q,v+.319+c,z+.123),.0014,P)
            rod(p(u+q,v+.319-side*.031,z+.106),p(u+q,v+.319+side*.06,z+.106),.008,ebony,12,.01)
            rod(p(u+q,v+.319+side*.054,z+.106),p(u+q,v+.319+side*.064,z+.106),.013,G,12,.013)
            rod(p(u+q,v+.319+side*.064,z+.106),p(u+q,v+.319+side*.091,z+.106),.009,D,12,.016)
            ball(p(u+q,v+.319+side*.091,z+.106),(.016,.008,.016),D,10,5)
            for j in range(2):
                Y=v+.319+c+(j-.5)*.005
                rod(p(u+q,Y-.002,z+.111),p(u+q,Y+.002,z+.111),.011,P,12)
        # End pin, tied silk loop and gathered red tassel.
        rod(p(u+.443,v+.319,z+.105),p(u+.485,v+.319,z+.105),.009,bronze,12,.013)
        for i in range(15):
            t=i*pi/7.5
            A=u+.484;B=v+.319+.009*cos(t)
            line((A,B,z+.105+.009*sin(t)),(A+.044,B+.008,z+.032+.007*sin(t)),.0025,satin)
            line((A+.044,B+.008,z+.032+.007*sin(t)),(A+.126+rr.uniform(-.018,.018),B+.017+.027*cos(t),z+.01+.006*sin(t)),.0025,satin)
    if style==3:
        # The open comb case, three shallow trays and a fine-toothed horn comb.
        group("DressingCasket",mass=3.6)
        a=u-.36
        for H,w,d,dz,m in [(.025,.688,.512,.05,D),(.068,.644,.467,.037,G),(.203,.648,.48,.263,W),(.354,.674,.49,.038,ebony),(.384,.656,.482,.024,G),(.401,.61,.433,.021,W)]:
            band(a,v,z+H,w,d,dz,m,.021)
        for i in range(3):
            k=z+.124+i*.089
            b(a,v-.244,k,.607,.012,.077,lg)
            b(a,v-.251,k,.547,.006,.048,D)
            rod(p(a,v-.261,k),p(a,v-.277,k),.026,G,16)
            for j in range(14):
                t=j*pi/7
                line((a+.031*cos(t),v-.277,k-.023+.031*sin(t)),(a+.031*cos(t+pi/7),v-.277,k-.023+.031*sin(t+pi/7)),.004,G)
        for i in [-1,1]:
            b(a+i*.294,v-.25,z+.209,.027,.023,.247,G)
            for j in [-1,1]:b(a+i*.278,v+.205*j,z+.407,.064,.047,.013,bronze)
        for i in range(3):
            group("RougeBox",mass=.18)
            a=u+.34+.198*i
            lathe(a,v-.164,z,[(.054,.001),(.083,.016),(.084,.048),(.087,.051),(.084,.057),(.054,.071),(.019,.077)],[J,lg,L][i],24)
            lathe(a,v-.164,z,[(.085,.041),(.086,.048)],G,24)
            lathe(a,v-.164,z,[(.086,.048),(.0865,.0497)],ebony)
            lathe(a,v-.164,z,[(.0845,.019),(.0845,.0203)],bronze)
            lathe(a,v-.164,z,[(.026,.076),(.024,.0776),(.021,.0785),(.016,.0796),(.009,.0808),(.003,.081)],inlay)
            lathe(a,v-.164,z,[(.0265,.0761),(.023,.0783)],G)
            for c in range(8):
                t=c*pi/4+i*.21;vs=[]
                for h in range(17):
                    f=h/16;k=.027+.043*f;tw=t+.19*f
                    for side in (-1,1):
                        w=side*.0071*sin(pi*f)**.82
                        rad=hypot(k,w)
                        H=.071+(.054-rad)*(.006/.035 if rad<.054 else .014/.03)
                        vs.append(p(a+k*cos(tw)-w*sin(tw),v-.164+k*sin(tw)+w*cos(tw),z+H+.00048))
                mesh(vs,[(j,j+2,j+3,j+1) for j in range(0,32,2)],bronze if i==0 else (G if c%2 else inlay),True)
                ball(p(a+.049*cos(t-.265),v-.164+.049*sin(t-.265),z+.072),(.0017,.0017,.0009),G,9,4)
        group("Comb",mass=.09)
        band(u+.588,v+.202,z+.013,.326,.057,.026,inlay,.014,.004)
        for edge in [-.018,.018]:
            line((u+.436,v+.202+edge,z+.026),(u+.74,v+.202+edge,z+.026),.00082,bronze)
        for i in range(42):
            X=u+.432+i*.0076;Y=v+.078+.012*((i-20.5)/20.5)**6
            rod(p(X,v+.18,z+.013),p(X,Y,z+.008),.00342,inlay,10,.00147)
            ball(p(X,Y,z+.008),(.00145,.0024,.00145),inlay,8,4)
        for i in range(6):
            for j in range(5):
                t=j*tau/5
                ball(p(u+.459+i*.051+.007*cos(t),v+.202+.007*sin(t),z+.026),(.004,.004,.0013),bronze,10,4)
            ball(p(u+.459+i*.051,v+.202,z+.026),(.004,.004,.002),lg,12,5)
        for i,m in enumerate([G,R,T,P]):
            xx=u+.967;yy=v+.292-.197*i
            start("丝线轴",xx,yy,z+.083,.124,.124,.166,.12)
            lathe(xx,yy,z,[(.062,0),(.062,.016),(.032,.018),(.032,.152),(.062,.154),(.062,.166)],D)
            lathe(xx,yy,z,[(.048,.018),(.048,.152)],m)
            for j in range(8):
                lathe(xx,yy,z,[(.049,.019+.017*j),(.049,.025+.017*j)],m,14)
            end()
    # Small salon-specific accessories.
    if style==0:
        for j in range(3):
            a=2.168+.016*j
            group("TiedAlbums",mass=.34)
            b(a,.562,z+.018+j*.042,.352,.415,.029,P)
            for c in (.002,.034):
                b(a,.562,z+c+j*.042,.36,.43,.005,"blue")
            b(a-.095,.646,z+.038+j*.042,.049,.188,.005,P)
            for n in range(7): b(a+.151,.398+n*.054,z+.038+j*.042,.047,.006,.006,G)
    if style==1:
        group("IncenseBurner",mass=2.85)
        a=2.176
        for t in (0,2*pi/3,4*pi/3):
            line((a+.109*cos(t),.495+.109*sin(t),z+.004),(a+.073*cos(t),.495+.073*sin(t),z+.119),.021,G)
        lathe(a,.495,z,[(.091,.082),(.123,.093),(.17,.161),(.16,.229),(.126,.266),(.151,.287),(.15,.292)],T)
        lathe(a,.495,z,[(.158,.287),(.158,.296),(.106,.317),(.077,.353),(.03,.361),(.015,.391),(.022,.402)],G)
        for s in (-1,1):
            b(a+s*.181,.495,z+.244,.029,.025,.12,G)
            b(a+s*.157,.495,z+.313,.08,.026,.019,G)
        for n in range(16):
            t=n*pi/8
            line((a+.089*cos(t),.495+.089*sin(t),z+.328),(a+.098*cos(t),.495+.098*sin(t),z+.341),.013,D)
    if style==3:
        group("BronzeMirror",mass=5.78)
        a=2.468;v=.654
        b(a,v,z+.023,.72,.232,.046,D)
        b(a,v,z+.067,.53,.192,.043,G)
        for s in (-1,1):
            b(a+s*.281,v,z+.302,.042,.058,.596,D)
            b(a+s*.281,v,z+.624,.057,.065,.058,G)
        line((a-.295,v,z+.407),(a+.295,v,z+.407),.019,G)
        rod(p(a,v-.023,z+.407),p(a,v+.023,z+.407),.256,G,48)
        rod(p(a,v-.025,z+.407),p(a,v+.025,z+.407),.239,D,48)
        rod(p(a,v-.028,z+.407),p(a,v+.028,z+.407),.229,M('BronzeGlass','#dec5a2',.17,.85),48)
        # A lobed bronze rim with tiny studs. Rear boss and tabs remain geometry.
        for i in range(32):
            t=i*pi/16
            X=a+.247*cos(t);Z=z+.407+.247*sin(t)
            ball(p(X,v-.024,Z),(.005,.004,.005),bronze,6,3)
            if i%4==0:
                X=a+.171*cos(t);Z=z+.407+.171*sin(t)
                rod(p(X,v+.027,Z),p(X,v+.036,Z),.039,bronze,12,.034)
                ball(p(X,v+.036,Z),(.014,.009,.014),G,8,4)
        rod(p(a,v+.028,z+.407),p(a,v+.043,z+.407),.058,bronze,20,.026)
        for i in [-1,1]:
            rod(p(a+i*.28,v-.049,z+.403),p(a+i*.28,v+.047,z+.403),.031,bronze,18)
            rod(p(a+i*.28,v-.06,z+.403),p(a+i*.28,v-.049,z+.403),.017,G,12,.021)
            ball(p(a+i*.281,v,z+.671),(.028,.031,.036),bronze,12,5)
            for s in [-1,1]:
                line((a+i*.284,v+s*.077,z+.081),(a+i*.284,v+s*.018,z+.256),.012,D)
    group("FlowerStand",mass=13)
    a,v=3.97,1.447
    table(a,v,.58,.58,.925,lg if style==2 else D)
    group("PlumBoughs",mass=6.7)
    lathe(a,v,.928,[(.098,0),(.102,.022),(.091,.029),(.107,.121),(.161,.253),(.16,.331),(.134,.373),(.065,.41),(.05,.484),(.058,.497),(.042,.497),(.039,.431)],J,24)
    for zz,rad in ((.256,.164),(.326,.162),(.484,.053)):
        lathe(a,v,.928,[(rad,zz-.009),(rad,zz+.009)],G,24)
    for t in (.3,2.12,4.55):
        end=(a+.038*cos(t),v+.038*sin(t),1.584)
        line((a,v,1.364),end,.009,D)
        for j in range(5):
            q,r,s=end
            t+=rr.uniform(-.77,.77)
            end=(q+.094*cos(t),r+.094*sin(t),s+rr.uniform(.076,.137))
            line((q,r,s),end,.007,D)
            twig=(q+.108*cos(t+1.4),r+.108*sin(t+1.4),s+.026)
            line((q,r,s),twig,.004,D)
            for e in (twig,end):
                q,r,s=e
                for n in range(5):
                    k=n*pi*.4
                    ball(p(q+.02*cos(k),r,s+.02*sin(k)),(.017,.012,.019),R if style in [2,3] else "silk",5,3)
                ball(p(q,r,s),(.011,.015,.01),G,5,3)

def needlework():
    """Paired seating, wound wooden rollers, partially worked scroll and tail."""
    st=random.Random(923)
    w=M("NeedleworkSilk","#507d69",.79)
    q=M("silk_thread","#e6b68c",.68)
    r=M("lacquer_frame","#983120",.36)
    b=M("oldBrass","#a47b42",.37,.57)
    p=M("silk_flower","#efe3bb",.64)
    l=M("silk_stem","#729469",.88)
    d=M("silk_deepGreen","#2f594c",.71)
    vermilion=M("silk_peach","#bc5b49",.71)
    x,y,z=-5.425,9.635,1.443
    group('Silk_frame',mass=11.5)
    for i in [-1,1]:
        X=x+i*.875
        for j in [-1,1]:
            Y=y+j*.405
            rod((X,Y,.483),(X,Y,z-.06),.031,r,12,.041)
            for H,radius,h,m in [(.486,.044,.048,b),(.534,.04,.017,r),(.557,.035,.015,b),(1.298,.042,.016,b),(1.319,.046,.045,r)]:
                rod((X,Y,H),(X,Y,H+h),radius,m,12)
            box((X,Y,1.373),(.096,.082,.1),r)
            rod((X,Y,1.384),(X-i*.253,Y,1.384),.019,r,10)
            rod((X,Y,1.123),(X-i*.253,Y,1.384),.012,r,10)
        rod((X,y-.41,.715),(X,y+.41,.715),.027,r,10)
        for a,c,t,m in [(-.534,.534,.038,"wood"),(-.395,.395,.049,r)]:
            rod((X,y+a,z-.038),(X,y+c,z-.038),t,m,20)
        for s in [-1,1]:
            for H,R,h,m in [(.407,.057,.032,b),(.439,.05,.009,"gold"),(.449,.049,.038,r),(.502,.043,.041,b)]:
                rod((X,y+s*H,z-.038),(X,y+s*(H+h),z-.038),R,m,20)
            ball((X,y+s*.56,z-.038),(.036,.045,.036),r,10,5)
        rod((X,y-.344,z-.038),(X,y+.344,z-.038),.054,w,28)
        Y=y+i*.405
        box((x,Y,z-.048),(1.754,.051,.063),r)
        box((x,Y,z-.011),(1.71,.053,.009),b)
        for j in range(28):
            X=x-.791+j*.0582
            rod((X,y+i*.33,z),(X+.019,Y+i*.023,z-.008),.0023,q,5)
            rod((X+.019,Y+i*.023,z-.008),(X+.041,y+i*.33,z),.0023,q,5)
    # Taut canvas sags slightly between the side laces.
    def pt(t,s,h=0):return (x+t,y+s,z+.014*(t/.875)**6+.002*sin(21*t+2*s)*cos(4*s)+h)
    mesh([pt(.875*(i/20-1),.34*(j/8-1)) for j in range(17) for i in range(41)],
         [(j*41+i,j*41+i+1,j*41+i+42,j*41+i+41) for j in range(16) for i in range(40)],w,True)
    def stitch(a,c,r,m,h=.003):
        rod(pt(*a,h),pt(*c,h),r,m,5)
    for i in [-1,1]:
        for j in range(32):
            t=.875*(j/16-1)
            for s,m in [(.326,q),(.304,b)]:
                stitch((t,i*s),(t+.0548,i*s),.0023,m)
    def ellipse(t,s,rx,ry,angle,H,m):
        points=[pt(t,s,H+.0025)]
        for j in range(10):
            a=j*pi/5;u=rx*cos(a);v=ry*sin(a)
            points.append(pt(t+u*cos(angle)-v*sin(angle),s+u*sin(angle)+v*cos(angle),H))
        mesh(points,[(0,i+1,(i+1)%10+1) for i in range(10)],m,True)
    def stem(t):return .101*sin(t*8.4)+.041*cos(t*17)
    for j in range(86):
        a=-.762+j*.017
        stitch((a,stem(a)),(a+.017,stem(a+.017)),.0037,p if j<76 else l)
    for j in range(8):
        t=-.684+.184*j;sgn=(-1)**j;s=stem(t)
        c=t+.037;f=s+sgn*.101
        stitch((t,s),(c,f),.0027,p)
        for i in [-1,1]:ellipse(t+i*.038,s+sgn*.042,.048,.015,i*sgn*.46,.005,l if i>0 else d)
        for i in range(6 if j<7 else 2):
            angle=i*pi/3+st.random()*.09
            X=c+.037*cos(angle);Y=f+.037*sin(angle)
            ellipse(X,Y,.032,.021,angle,.006,p if j%2 else vermilion)
            stitch((c+.011*cos(angle),f+.011*sin(angle)),(X+.012*cos(angle),Y+.012*sin(angle)),.0018,q,.009)
        ellipse(c,f,.015,.015,0,.011,'gold')
    # Slack thread trails to the unfinished blossom and a planted needle.
    for j in range(28):
        def tail(k):
            t=k/28
            return pt(.638+.075*t+.05*sin(t*6),stem(.604)-.101-.087*t,.017*t**5+.003)
        rod(tail(j),tail(j+1),.0015,vermilion,5)
    rod(tail(28),pt(.683,stem(.604)-.214,.002),.0025,M('silverNeedle','#dfd9c0',.21,.74),7,.0007)
    # Pleated bolt wound around left roller. The cloth fringe and frame travel together.
    def drop(i,j,off=0):
        t=i/28-.5;s=j/14
        X=x-.875-.055-.019*s+.008*cos(12*s+3*t)+(.004+.017*s)*cos(37*t+s)
        Y=y+t*(.67+.051*s)
        Z=z-.038-.482*s+.025*sin(t*28)*s*s+.012*cos(12*t)*s
        return X-off,Y,Z
    mesh([drop(i,j) for j in range(15) for i in range(29)],[(j*29+i,j*29+i+1,j*29+i+30,j*29+i+29) for j in range(14) for i in range(28)],w,True)
    for j in (12.7,13.41):
        for i in range(28):rod(drop(i,j,.003),drop(i+1,j,.003),.003,q,5)
    for i in range(29):
        a,c,k=drop(i,14);rod((a,c,k),(a+.004,c-.008,k-.033-st.random()*.018),.0026,p,5)
    # A pair of low, opposing seats. Space between the seats and frame remains clear.
    for j in [-1,1]:
        group('EmbroideryBench',mass=4.8)
        Y=y+j*.94
        for i in [-1,1]:
            for k in [-1,1]:
                rod((x+.328*i,Y+.16*k,.48),(x+.301*i,Y+.132*k,.895),.021,'dark',10,.029)
                rod((x+.324*i,Y+.156*k,.515),(x+.324*i,Y+.156*k,.538),.024,b,10)
            box((x,Y+i*.13,.863),(.634,.044,.064),'dark')
            box((x+.306*i,Y,.696),(.036,.29,.04),'dark')
        box((x,Y,.899),(.744,.368,.051),'dark')
        box((x,Y,.925),(.72,.348,.012),b)
        box((x,Y,.953),(.69,.328,.051),vermilion)

