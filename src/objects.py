# 依据故宫故画001038的登记题材创作，屏上花枝及器物纹饰为手工构形。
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
    def cup(u,v,z):
        start("青瓷茗盏",u,v,z+.043,.148,.148,.086,.22)
        lathe(u,v,z,[(.052,0),(.085,.003),(.099,.014),(.097,.018),(.086,.015),(.052,.01)],cel,24)
        lathe(u,v,z,[(.032,.01),(.032,.023),(.04,.025),(.055,.04),(.064,.06),(.074,.096),(.068,.096),(.056,.06),(.04,.04),(.012,.036)],J,24)
        lathe(u,v,z,[(.057,.063),(.061,.071)],tea_liquid,24)
        lathe(u,v,z,[(.074,.094),(.074,.097)],bronze,24)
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
    # In the portrait passage a small upright paper support faces the painter.
    if style==0:
        group("Handscroll",mass=1.2)
        A=u-.226
        for aa in [-1,1]:
            xx=A+.302*aa
            line((xx,v+.29,z+.02),(xx,v+.14,z+.93),.018,R)
            line((xx,v-.109,z+.01),(xx,v+.192,z+.595),.016,D)
            b(xx,v+.096,z+.012,.045,.465,.024,R)
        line((A-.36,v+.265,z+.147),(A+.36,v+.265,z+.147),.02,D)
        def easel(i,k,t=0):return p(A+i,v+.292-k*.165-t,z+k)
        for t,w,h,m in [(0,.34,.386,lg),(.004,.324,.366,G),(.006,.314,.356,P)]:
            mesh([easel(i,k,t) for i,k in ((-w,.514-h),(w,.514-h),(w,.514+h),(-w,.514+h))],[(0,1,2,3)],m)
        # Small wash marks on otherwise empty silk. No human portrait.
        for i in range(6):
            a=-.21+i*.074
            for j in range(5):
                d=rr.uniform(-.039,.039);k=rr.uniform(.238,.344)
                rod(easel(a,k,.009),easel(a+d,k+rr.uniform(-.02,.025),.009),.002,"Moonblue1",5)
        mesh([easel(i,k,.011) for i,k in ((.221,.205),(.253,.205),(.253,.237),(.221,.237))],[(0,1,2,3)],R)
        group('InkStone',mass=.73)
        band(u-.737,v-.297,z+.018,.31,.19,.036,ebony,.059,.004)
        lathe(u-.802,v-.297,z+.036,[(.076,0),(.079,.018),(.073,.025),(.061,.023),(.052,.005)],"ink",24)
        lathe(u-.802,v-.297,z+.042,[(.059,0),(.059,.005)],M('InkPool','#0e0c0a',.125),24)
        for i in range(3):b(u-.646+i*.016,v-.297,z+.039,.005,.111,.004,G)
        group("WaterPourer",mass=.43)
        lathe(u-.91,v+.16,z,[(.071,0),(.071,.015),(.1,.04),(.121,.091),(.117,.122),(.122,.13),(.108,.131),(.103,.108),(.084,.038)],cel,26)
        lathe(u-.91,v+.16,z+.074,[(.099,0),(.104,.013)],M("Washwater","#597169",.14),24)
        group("Brushcloth",mass=.064)
        band(u-.099,v-.328,z+.01,.581,.202,.02,P,.018)
        for j in range(3):
            b(u-.362+j*.014,v-.328,z+.021,.006,.179,.002,L)
        for i,m in enumerate([R,T,G]):
            group("Pigments",mass=.24)
            xx=u+.665;yy=v+.24-i*.235
            lathe(xx,yy,z,[(.058,0),(.093,.029),(.096,.041),(.091,.041),(.074,.024)],J,18)
            lathe(xx,yy,z,[(.07,.022),(.078,.029)],m)
            for n in range(6):
                a=n*pi/3
                ball(p(xx+.036*cos(a),yy+.04*sin(a),z+.029),(.009,.006,.003),m,6,3)
        for i in range(3):
            group("Brush",mass=.065)
            xx=u+.938+i*.06
            line((xx,v-.299,z+.013),(xx,v+.144,z+.013),.011,W)
            line((xx,v+.144,z+.013),(xx,v+.174,z+.013),.012,ebony)
            line((xx,v+.17,z+.013),(xx,v+.18,z+.013),.013,G)
            rod(p(xx,v+.178,z+.013),p(xx,v+.231,z+.013),.012,P,10,.006)
            rod(p(xx,v+.23,z+.013),p(xx,v+.249,z+.013),.006,"ink",10,.001)
            for j in range(3):line((xx,v-.299+j*.018,z+.013),(xx,v-.29+j*.018,z+.013),.0115,ebony)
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
        for i,j in [(4,4),(13,4),(3,14),(15,13),(9,11)]:
            for k in range(i-2,i+3):
                for n in range(j-1,j+2):
                    if rr.random()>.45:
                        lathe(u+(k-9)*.04,v+(n-9)*.04,z+.102,[(.015,0),(.019,.007),(.013,.015)],rr.choice([ebony,inlay]),12)
        for a in [-1,1]:
            xx=u+a*.64;yy=v+a*.21
            start("棋笥",xx,yy,z+.083,.266,.266,.166,.5)
            lathe(xx,yy,z,[(.07,0),(.127,.045),(.135,.103),(.11,.135),(.129,.144),(.07,.167)],D)
            lathe(xx,yy,z,[(.113,.128),(.13,.14)],G)
            end()
    if style==2:
        group("Guqin",mass=2.1)
        # Waist, shoulders and the slightly convex lacquer soundboard.
        contour=[(-.672,.071),(-.657,.079),(-.614,.078),(-.585,.061),(-.536,.062),(-.508,.082),(-.278,.092),(-.223,.077),(-.174,.078),(-.134,.098),(.285,.111),(.358,.123),(.415,.124),(.472,.093),(.521,.094),(.548,.116),(.613,.116),(.647,.104)]
        vs=[];fs=[]
        for i,(a,r) in enumerate(contour):
            for t in range(12):
                k=t*pi/6
                vs.append(p(u+a,v+r*cos(k),z+.057+(.043 if t<7 else .023)*sin(k)))
            if i:
                for t in range(12):
                    l=(i-1)*12+t;h=(i-1)*12+(t+1)%12
                    fs.append((l,h,h+12,l+12))
        mesh(vs,fs,M("QinLacquer","#301612",.24),True)
        mesh(vs,[tuple(reversed(range(12))),tuple(range(len(vs)-12,len(vs)))],D)
        for a in [-.548,.54]:
            for q in [-.043,.043]:lathe(u+a,v+q,z,[(.016,.003),(.019,.013),(.012,.042)],G,10)
        for a in [-.626,.594]:
            b(u+a,v,z+.101,.016,.17,.019,D)
            b(u+a,v,z+.113,.013,.17,.005,G)
        for a in range(7):
            line((u-.626,v+(a-3)*.018,z+.116),(u+.594,v+(a-3)*.023,z+.116),.00148,P)
            b(u+.621,v+(a-3)*.023,z+.091,.027,.014,.024,G)
        for a in [1/8,1/6,1/5,1/4,1/3,2/5,1/2,3/5,2/3,3/4,4/5,5/6,7/8]:
            ball(p(u-.626+1.22*a,v+.065,z+.086),(.006,.007,.004),inlay,8,3)
        cup(u+.92,v-.231,z)
        # Four-string pipa with turned pegs and raised frets.
        group("Pipa",mass=1.65)
        vv=[];ff=[]
        for i,(a,w) in enumerate([(-.515,.06),(-.48,.124),(-.396,.176),(-.285,.192),(-.172,.169),(-.062,.119),(.042,.065),(.131,.041),(.327,.03),(.386,.041),(.466,.03)]):
            for j in range(16):
                t=j*pi/8
                vv.append(p(u+a,v+.319+cos(t)*w,z+.104+min(.52*w,.096)*sin(t)*(.12 if j<9 else 1)))
            if i:
                for j in range(16):
                    h=(i-1)*16+j;k=(i-1)*16+(j+1)%16
                    ff.append((h,k,k+16,h+16))
        mesh(vv,[f for i,f in enumerate(ff) if i%16<8],M("lacquer_pipa","#bd8343",.34),True)
        mesh(vv,[f for i,f in enumerate(ff) if i%16>=8]+[tuple(range(16)),tuple(range(len(vv)-16,len(vv)))],D,True)
        for i in range(11):
            b(u-.155+.041*i,v+.319,z+.123,.009,.064+.091*max(0,1-i/6),.015,inlay)
        for a in [-.357,.352]:b(u+a,v+.319,z+.128,.031,.108,.022,ebony)
        for i in range(4):
            line((u-.352,v+.319+(i-1.5)*.017,z+.142),(u+.352,v+.319+(i-1.5)*.012,z+.142),.0018,G)
            q=.321+i*.037;side=(-1)**i
            rod(p(u+q,v+.319,z+.106),p(u+q,v+.319+side*.076,z+.106),.007,ebony,10,.015)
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
            lathe(a,v-.164,z,[(.027,.076),(.021,.081)],inlay,16)
        group("Comb",mass=.09)
        b(u+.588,v+.202,z+.013,.326,.057,.026,inlay)
        for i in range(42):
            line((u+.43+i*.0076,v+.202,z+.013),(u+.43+i*.0076,v+.078,z+.008),.0028,inlay)
        for i in range(6):ball(p(u+.459+i*.05,v+.202,z+.026),(.012,.014,.004),G,8,4)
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

