# 依据故宫故画001614的登记题材创作，屏上花枝及器物纹饰为手工构形。
def furnish(x,y,style):
    rr=random.Random(107+style)
    D,G,W,P,J,T,R="dark","gold","wood","paper","porcelain","jade","red"
    def p(i,j,k): return x+i,y+j,.48+k
    def b(i,j,k,w,d,h,m): box(p(i,j,k),(w,d,h),m)
    def line(a,c,r,m): rod(p(*a),p(*c),r,m,6 if r<.018 else 12)
    def lathe(i,j,k,path,m,n=16):
        vs=[p(i+r*math.cos(a*2*pi/n),j+r*math.sin(a*2*pi/n),k+z) for r,z in path for a in range(n)]
        fs=[(u+a,u+(a+1)%n,u+n+(a+1)%n,u+n+a) for u in range(0,len(vs)-n,n) for a in range(n)]
        fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
        mesh(vs,fs,m,True)
    def start(label,u,v,z,w,d,h,mass):
        group({'丝线轴':'Spool','棋笥':'WeiqiCaddy','绣墩':'SilkStool','执壶':'Ewer','青瓷茗盏':'CeladonCup'}[label],mass=mass)
    def end(): group("Inlay")
    def table(u,v,w,d,h,m):
        # Waisted apron, flush top and mitred spandrels.
        b(u,v,h-.034,w,d,.068,m)
        b(u,v,h-.076,w-.06,d-.06,.018,G)
        b(u,v,h-.098,w-.1,d-.1,.035,D)
        b(u,v,h-.148,w-.09,d-.09,.066,m)
        for a in (-1,1):
            for c in (-1,1):
                i=u+a*(w*.5-.09);j=v+c*(d*.5-.09)
                b(i,j,(h-.16)/2,.08,.08,h-.16,m)
                b(i,j,.058,.092,.092,.09,D)
                b(i,j,.109,.084,.084,.012,G)
                b(i-a*.03,j,h-.206,.144,.082,.05,m)
                if w>1:
                    b(i-a*.09,j,h-.25,.09,.058,.11,m)
                    b(i-a*.138,j,h-.21,.1,.053,.05,m)
                    b(i-a*.175,j,h-.237,.042,.053,.1,m)
                    b(i-a*.135,j,h-.29,.096,.053,.026,m)
            if w>1:
                b(u,v+a*(d/2-.043),h-.143,w-.22,.011,.008,G)
                b(u+a*(w/2-.09),v,.24,.044,d-.18,.053,D)
    def stool(u,v):
        start("绣墩",u,v,.233,.5,.5,.466,5)
        table(u,v,.5,.5,.416,D)
        b(u,v,.44,.459,.459,.048,R)
        b(u,v,.433,.464,.464,.009,G)
        end()
    def cup(u,v,z):
        start("青瓷茗盏",u,v,z+.043,.148,.148,.086,.22)
        lathe(u,v,z,[(.032,0),(.032,.013),(.04,.015),(.055,.03),(.064,.05),(.074,.086),(.067,.086),(.056,.05),(.04,.03),(.012,.026)],J)
        lathe(u,v,z,[(.056,.056),(.062,.063)],W)
        end()
    def tea(u,v,z):
        cup(u-.393,v-.26,z)
        cup(u+.482,v+.078,z)
        start("执壶",u,v,z+.152,.398,.23,.304,1.26)
        lathe(u,v,z,[(.065,0),(.065,.02),(.092,.043),(.114,.112),(.108,.163),(.08,.197),(.055,.22),(.047,.251),(.062,.259),(.06,.266)],J)
        lathe(u,v,z,[(.065,.266),(.052,.278),(.017,.283),(.011,.295),(.017,.3),(.014,.307)],G)
        line((u+.069,v,z+.11),(u+.14,v,z+.158),.028,J)
        line((u+.14,v,z+.158),(u+.19,v,z+.243),.02,J)
        pts=[(u-.071,v,z+.09),(u-.144,v,z+.112),(u-.176,v,z+.179),(u-.148,v,z+.242),(u-.053,v,z+.244)]
        for a,c in zip(pts,pts[1:]): line(a,c,.013,J)
        end()
    def byobu(u,v,w):
        b(u,v,1.32,w,.064,2.27,D)
        b(u,v,1.486,w-.235,.074,1.782,G)
        b(u,v,1.486,w-.266,.078,1.752,T)
        b(u,v,1.486,w-.433,.08,1.595,P)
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
        if style!=1:
            rod(p(u+.4,v-.0407,1.891),p(u+.4,v-.04,1.891),.203,"silk" if style==0 else "red",46)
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
    if style!=2:
        group("PlumScreen",mass=51)
        byobu(.3,1.977,3.43)
    u=-1.83;v=-.135;z=.815
    group("LongDesk",mass=38)
    table(u,v,2.47,1.107,z,D)
    stool(u-.31,v-.934)
    stool(u+.378,v+.956)
    group("TeaDesk",mass=21)
    table(2.67,.34,1.57,.98,z,D)
    stool(2.74,-.667)
    z+=.006
    tea(2.67,.34,z)
    # Runner 
    b(u,v,.001,3.47,2.81,.002,("blue","red","jade","blue")[style])
    for a in (-1,1):
        for n in range(35):
            xx=u+(n-17)*.095
            b(xx,v+a*1.26,.003,.063,.012,.003,G)
            b(xx+.027,v+a*1.226,.003,.012,.066,.003,G)
            b(xx+.058,v+a*1.201,.003,.066,.012,.003,G)
    for a in (-1,1):
        b(u,v+a*1.317,.003,3.38,.02,.004,G)
        b(u+a*1.687,v,.003,.02,2.65,.004,G)
    if style==0:
        group("Handscroll",mass=1.2)
        b(u-.195,v,z+.004,1.376,.744,.008,P)
        for a in (-1,1):
            xx=u-.195+a*.684
            line((xx,v-.47,z+.038),(xx,v+.47,z+.038),.024,D)
            line((xx,v-.385,z+.038),(xx,v+.385,z+.038),.039,P)
            b(xx-a*.129,v,z+.01,.119,.736,.008,T)
        for i in range(16):
            for j in range(rr.randrange(8,12)):
                if rr.random()>.07:
                    a=u+.227-.048*i+rr.uniform(-.002,.002);c=v+.253-j*.052
                    for k in range(4):
                        box(p(a+rr.uniform(-.011,.011),c+rr.uniform(-.014,.014),z+.009),(.017+rr.random()*.016,.004+rr.random()*.005,.001),"ink",(0,0,rr.choice([.04,.86,1.39,1.75])))
        b(u-.562,v-.251,z+.011,.061,.061,.005,R)
        for i,m in enumerate([R,T,G]):
            group("Pigments",mass=.24)
            xx=u+.778;yy=v+.24-i*.235
            lathe(xx,yy,z,[(.058,0),(.093,.029),(.096,.041),(.091,.041),(.074,.024)],J)
            lathe(xx,yy,z,[(.07,.022),(.078,.029)],m)
        for i in range(3):
            group("Brush",mass=.065)
            xx=u+.989+i*.049
            line((xx,v-.299,z+.013),(xx,v+.144,z+.013),.011,W)
            line((xx,v+.144,z+.013),(xx,v+.227,z+.013),.012,D)
    if style==1:
        group("BoardAndGame",mass=8)
        b(u,v,z+.05,.781,.781,.1,W)
        for i in range(19):
            b(u,v+(i-9)*.04,z+.101,.722,.002,.002,D)
            b(u+(i-9)*.04,v,z+.101,.002,.722,.002,D)
        for i,j in [(4,4),(13,4),(3,14),(15,13),(9,11)]:
            for k in range(i-2,i+3):
                for n in range(j-1,j+2):
                    if rr.random()>.45:
                        lathe(u+(k-9)*.04,v+(n-9)*.04,z+.102,[(.015,0),(.019,.007),(.013,.015)],rr.choice([D,P]),8)
        for a in [-1,1]:
            xx=u+a*.64;yy=v+a*.21
            start("棋笥",xx,yy,z+.083,.266,.266,.166,.5)
            lathe(xx,yy,z,[(.07,0),(.127,.045),(.135,.103),(.11,.135),(.129,.144),(.07,.167)],D)
            lathe(xx,yy,z,[(.113,.128),(.13,.14)],G)
            end()
    if style==2:
        group("Guqin",mass=2.1)
        b(u,v,z+.038,1.4,.175,.076,D)
        b(u-.35,v,z+.036,.552,.23,.071,D)
        b(u+.448,v,z+.036,.315,.199,.072,D)
        for a in [-1,1]:
            b(u+a*.64,v,z+.086,.012,.181,.02,G)
        for a in range(7):
            line((u-.647,v+(a-3)*.021,z+.096),(u+.647,v+(a-3)*.021,z+.096),.00176,P)
        for a in range(13):
            b(u-.573+.0955*a,v+.079,z+.079,.012,.012,.008,G)
        cup(u+.92,v-.231,z)
    if style==3:
        group("Embroidery",mass=1.4)
        b(u,v,z+.017,1.545,.676,.034,G)
        b(u,v,z+.036,1.45,.595,.007,R)
        for n in range(8):
            s=u-.626+n*.176
            for a in range(6):
                t=a*math.pi/3
                lathe(s+.04*math.cos(t),v+.051*math.sin(t),z+.04,[(.023,0),(.021,.004)],P,6)
        for i,m in enumerate([G,R,T,P]):
            xx=u+.967;yy=v+.292-.197*i
            start("丝线轴",xx,yy,z+.083,.124,.124,.166,.12)
            lathe(xx,yy,z,[(.062,0),(.062,.016),(.032,.018),(.032,.152),(.062,.154),(.062,.166)],D)
            lathe(xx,yy,z,[(.048,.018),(.048,.152)],m)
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
    group("FlowerStand",mass=13)
    a,v=3.97,1.447
    table(a,v,.58,.58,.925,D)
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
