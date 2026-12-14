# Match the visible working groups of the scroll and free up the aisles.
# All dimensions are inferred from proportions relative to a seated adult.
def domestic():
    brass=M('AntiqueGold','#b99757',.39,.68)
    tea=M('MalachiteBronze','#44615b',.48,.49)
    damask=M('Damask','#a83325',.63)
    border=M('SilkenBorder','#3d6962',.66)
    field=M('FeltSatin','#5a785e',.71)
    dark='ebony';paper='ricePaper';red='lacquer_crimson'
    stone='celadon_glaze'
    def shift(vs,dx,dy,dz=0):
        vs[:]=[(a+dx,b+dy,c+dz) for a,b,c in vs]
    for name,co,kg,piv,vs,fs,mi,sm in list(records):
        if not vs:continue
        arr=np.asarray(vs)
        a,b,h=(arr.min(0)+arr.max(0))*.5
        room=co.name[:2]
        if room not in ('02','03','04','05'):continue
        if name=='Inlay' and any(m.startswith("silk_carpet") for m in mi):
            # The floor in front of the artist is bare, the blue carpet belongs behind.
            for t in range(len(fs)-1,-1,-1):
                if not mi[t].startswith('silk_carpet'):
                    del fs[t];del mi[t];del sm[t]
            tx,ty,scale={'02':(-5.425,9.63,.91),'03':(-16.61,9.08,.91),'04':(18.20,7.89,1),'05':(2,-4.54,.82)}[room]
            # Keep only the body so discarded trim will not affect UV scale.
            used=sorted(set(i for f in fs for i in f));lut={i:j for j,i in enumerate(used)}
            vs[:]=[(tx+(vs[i][0]-a)*scale,ty+(vs[i][1]-b)*scale,vs[i][2]+.0015) for i in used]
            fs[:]=[tuple(lut[i] for i in f) for f in fs]
            continue
        if name=='PlumScreen':
            for t in range(len(fs)-1,-1,-1):
                if mi[t].startswith('Moonblue'):
                    del fs[t];del mi[t];del sm[t]
            shift(vs,-.83,.28);continue
        if not kg or piv or name in ('Silk_frame','EmbroideryBench'):continue
        if name in ('FlowerStand','PlumBoughs'):
            dx,dy={'02':(2.56,1.17),'03':(.20,.85),'04':(.95,-.48),'05':(.63,-.24)}[room]
            shift(vs,dx,dy);continue
        cx={'02':0,'03':-20,'04':20,'05':2}[room]
        if a>cx+1.75:
            dx,dy={'02':(1.11,2.66),'03':(.68,.49),'04':(-.94,.66),'05':(1.08,-1.99)}[room]
            shift(vs,dx,dy);continue
        if room=='05':
            shift(vs,-.56,-.78);continue
        if room=='04':continue
        # Shorter desks; sockets, casters and all objects keep their own size.
        delta=.147 if room=='03' else .124
        if name=='LongDesk':
            vs[:]=[(x,y,z-delta*min(1,max(0,(z-.55)/.50))) for x,y,z in vs]
            if room=='02':
                vs[:]=[(-1.83+(x+1.83)*.785,8.865+(y-8.865)*1.156,z) for x,y,z in vs]
                mi[:]=[field if m=='lacquer_green' else dark if m=='dark' else m for m in mi]
        elif name=='SilkStool':
            vs[:]=[(x,y,z-delta*.55*min(1,max(0,(z-.48)/.405))) for x,y,z in vs]
            if room=='02':shift(vs,0,-.053 if b<8.865 else .053)
        else:shift(vs,0,0,-delta)
        if room=='02':shift(vs,.52,-.49)
        elif room=='03':shift(vs,.07,-.17)
    def turned(x,y,z,sections,mat,N=24):
        N=max(N,56 if max(i[1] for i in sections)>.07 else 32)
        vs=[(x+r*cos(i*tau/N),y+r*sin(i*tau/N),z+h) for h,r in sections for i in range(N)]
        fs=[(j*N+i,j*N+(i+1)%N,j*N+(i+1)%N+N,j*N+i+N) for j in range(len(sections)-1) for i in range(N)]
        mesh(vs,fs,mat,True)
        if mat!=brass:mesh(vs,[tuple(reversed(range(N))),tuple(range(len(vs)-N,len(vs)))],mat)
    def console(x,y,w=.74,d=2.6,m=red,top='blue',h=.95):
        group('OfferingTable',mass=25)
        z=.48+h
        for dh,dx,dy,t,mat in [(-.024,0,0,.038,m),(-.008,-.014,-.014,.009,brass),(-.004,-.063,-.063,.008,top),(-.059,.052,.048,.038,m),(-.093,.087,.081,.032,m)]:
            box((x,y,z+dh),(w-dx,d-dy,t),mat)
        for s in (-1,1):
            for q in (-1,1):
                u=x+(w/2-.077)*s;v=y+(d/2-.07)*q
                box((u,v,z-h*.5),(.061,.061,h-.016),m)
                box((u,v,.506),(.075,.075,.052),dark)
                box((u,v,.54),(.071,.07,.018),brass)
                box((u,v,z-.129),(.078,.076,.037),m)
                for i in (0,1):
                    beam((u,v,z-.314),(u-.228*s*i,v-.228*q*(1-i),z-.093),.032,.03,m)
            box((x+s*(w*.5-.077),y,.69),(.039,d-.105,.044),m)
            box((x,y+s*(d*.5-.07),.741),(w-.117,.04,.041),m)
        return z
    def vessel(x,y,z,body=tea):
        group('BronzeGu',mass=3.26)
        path=[(0,.148),(.012,.155),(.044,.147),(.052,.136),(.132,.09),(.208,.083),(.221,.097),(.286,.095),(.312,.081),(.397,.089),(.506,.128),(.573,.175),(.591,.21),(.608,.21),(.614,.196),(.599,.181),(.531,.128),(.422,.075),(.376,.066)]
        turned(x,y,z,path,body,32)
        for H,r in [(.021,.154),(.095,.118),(.216,.099),(.289,.096),(.315,.083),(.42,.098),(.602,.212)]:
            turned(x,y,z,[(H,r-.002),(H+.003,r+.002),(H+.009,r)],brass,32)
        for j in range(16):
            a=j*pi/8
            def at(r,H,dt=0):return (x+cos(a+dt)*r,y+sin(a+dt)*r,z+H)
            for s in [-1,1]:
                rod(at(.109,.46),at(.179,.573,s*.151),.003,brass,5)
                rod(at(.15,.052,s*.16),at(.09,.141),.003,brass,5)
    def ewers(x,y,z):
        group('WhitePorcelain',mass=1.3)
        turned(x,y,z,[(0,.081),(.018,.087),(.032,.074),(.056,.091),(.12,.126),(.181,.12),(.215,.084),(.233,.081),(.244,.092),(.253,.093),(.257,.08),(.237,.063),(.198,.079),(.15,.114),(.101,.096),(.054,.06)],stone,32)
        for h,r in [(.032,.078),(.178,.124),(.244,.095)]:turned(x,y,z,[(h,r),(h+.005,r)],brass)
        for s in [-1,1]:
            for j in range(8):
                def loop(k):return (x+s*(.104+.065*sin(k*pi/8)),y,z+.147+.051*cos(k*pi/8))
                rod(loop(j),loop(j+1),.012,stone,7)
    def volumes(x,y,z,num=3):
        for n in range(num):
            group('BoundVolume',mass=.56)
            a=x+.013*n;b=y+.009*n;t=z+n*.057
            box((a,b,t+.028),(.396,.485,.041),paper)
            for v in (.005,.051):box((a,b,t+v),(.411,.5,.009),['blue','jade','lacquer_green','blue'][n%4])
            box((a-.13,b+.064,t+.056),(.06,.233,.0017),'ivory')
            for j in range(5):
                u=a+.192;l=b-.174+.087*j
                box((u,l,t+.0555),(.038,.005,.0035),'silk')
                box((u+.014,l,t+.028),(.004,.004,.053),'silk')
                for k in (-1,1):box((a,b+k*.244,t+.016+j*.006),(.388,.0015,.0008),'reedDark')
    def scrolls(x,y,z):
        group('ScrollJar',mass=6.8)
        turned(x,y,z,[(0,.176),(.025,.182),(.04,.17),(.16,.167),(.30,.169),(.342,.196),(.396,.208),(.41,.205),(.41,.188),(.392,.19),(.355,.169),(.30,.153),(.09,.141)],tea,36)
        for h,r in [(.01,.183),(.048,.172),(.079,.171),(.314,.183),(.395,.21)]:
            turned(x,y,z,[(h,r),(h+.008,r)],brass,32)
        for j in range(6):
            end=(x+.22*cos(j*tau/6),y+.22*sin(j*tau/6),z+.965+.125*cos(7*j))
            a=Vector((x+.065*cos(j*tau/6),y+.065*sin(j*tau/6),z+.19));b=Vector(end);dir=(b-a).normalized()
            rod(a,b,.052,border if j%2 else 'reedSilk',16)
            for h,m in [(-.012,'gold'),(-.056,damask),(-.254,damask)]:rod(b+dir*h,b+dir*(h+.012),.054,m,16)
            rod(b,b+dir*.042,.029,dark,12);rod(b+dir*.041,b+dir*.05,.033,brass,14)
    # Pale honed paving, with the narrow eased edge catching a little of the daylight.
    shade=[M('PaverInner'+str(i),'#'+c,.61) for i,c in enumerate(['d7c7ac','d4c4ac','d3c2ac','cfc0aa','d2c5af'])]
    rr=random.Random(7809)
    for X,Y,w,d in [(0,9,16,8),(-20,8,12,7),(20,8,12,7)]:
        zone('14 · 磨砖铺地')
        group('Honed_paving')
        for i in range(w):
            for j in range(d):
                u=X-w/2+i+.5;v=Y-d/2+j+.5
                a=.4994
                vv=[(u+t*(a-g),v+r*(a-g),h) for h,g in [(.48025,0),(.4819,.002)] for t,r,_ in cube[:4]]
                mesh(vv,cf[1:],rr.choice(shade))
    # Original, segment 4. Twin red-legged side tables flank the rear opening.
    zone('05 · 乐舞平轩')
    for s in [-1,1]:
        a=2+s*2.73;b=-5.1
        z=console(a,b,.76,2.04)
        vessel(a,b-.28,z);ewers(a,b-.72,z)
        for j in (0,1):
            group('PorcelainSaucer',mass=.26)
            turned(a,b+.277+j*.313,z,[(0,.068),(.011,.064),(.022,.093),(.048,.128),(.057,.137),(.061,.136),(.056,.123),(.025,.075)],stone)
        group('InnerMuslin')
        u=a+s*.647;v=-3.91
        for i in range(2):
            he=3.553
            h=2.998 if i==0 else .355
            start=.035 if i==0 else -1.926
            wid=.895 if i==0 else 2
            pts=[];ff=[]
            for j in range(24):
                for k in range(33):
                    t=j/23;r=k/32
                    xx=u+(start+r*wid)*s
                    zz=he-h*t+.018*cos(26*r)*t
                    pts.append((xx,v+.056*cos(r*42+.46*t)+.023*sin(t*5),zz))
                    if k and j:
                        l=j*33+k;ff.append((l-34,l-33,l,l-1))
            mesh(pts,ff,'clothIvory',True)
        block(u+.47*s,v,1.95,.884,.13,2.93)
        for k in [0,1]:
            xx=u+s*(.014+k*.936)
            box((xx,v-.06,2.052),(.09,.095,3),'blue')
            for j in range(15):ball((xx,v-.115,.693+j*.196),(.024,.013,.046),brass,6,3)
    # A side desk, incense wares, folded volumes and needlework supplies.
    zone('02 · 弈棋与织绣')
    z=console(-6.944,10.995,.718,2.491,'dark','ebony',.862)
    volumes(-6.936,10.241,z,4);vessel(-6.944,11.757,z);ewers(-6.93,11.23,z)
    group('SilkBasket',mass=2.45)
    turned(-6.955,10.776,z,[(0,.133),(.044,.152),(.166,.184),(.171,.175),(.153,.161),(.04,.125)],'reedDark')
    for j in range(8):
        h=j*.019;turned(-6.955,10.776,z,[(h,.137+h*.28),(h+.006,.14+h*.28)],'reedSilk')
    for j in range(5):
        a=tau*j/5;ball((-6.955+.086*cos(a),10.776+.086*sin(a),z+.16),(.067,.06,.07),[border,damask,'silk','blue','paper'][j],12,7)
    z=console(-3.443,12.224,3.76,.718,red,'lacquer_green',.847)
    group('TextileRolls',mass=3.2)
    for j,mat in enumerate([border,'silk',damask]):
        v=12.126+(j%2)*.201;t=z+.094+(j//2)*.15
        if j==2:v=12.229
        rod((-4.956,v,t),(-3.78,v,t),.092,mat,26)
        for x in [-4.82,-3.916]:rod((x,v,t),(x+.014,v,t),.094,'gold',22)
        for x in [-4.956,-3.78]:rod((x-.032,v,t),(x+.032,v,t),.031,'dark',14)
    group('RoundMirror',mass=4.39)
    a=-2.591;v=12.288
    box((a,v,z+.024),(.86,.31,.048),red)
    for s in [-1,1]:
        rod((a+.318*s,v,z+.048),(a+.318*s,v,z+.735),.031,red,12)
        rod((a+.318*s,v,z+.611),(a+.318*s,v,z+.643),.038,brass)
        ball((a+.318*s,v,z+.736),.048,brass)
    rod((a,v+.04,z+.428),(a,v-.035,z+.428),.301,brass,48)
    rod((a,v-.036,z+.428),(a,v-.043,z+.428),.28,'BronzeGlass',48)
    volumes(-1.94,12.25,z,2)
    zone('03 · 写照')
    scrolls(-22.756,9.987,.48)
    scrolls(-25.329,6.82,.48)
    zone('04 · 梳妆')
    z=console(17.356,10.64,4.59,.811,red,'lacquer_green',.92)
    volumes(16.112,10.649,z,4);volumes(16.683,10.631,z,3)
    vessel(18.519,10.631,z);ewers(18.972,10.621,z)
    scrolls(19.972,10.817,.48)
    # A partly open volume with ruled leaves and thread binding.
    group('OpenAlbum',mass=.82)
    x=17.567;y=10.562
    for s in [-1,1]:
        box((x+.216*s,y,z+.014),(.427,.551,.028),'lacquer_green')
        for j in range(7):
            box((x+.216*s,y,z+.032+.006*j),(.42-j*.004,.536-j*.003,.0059),paper)
        for j in range(10):
            xx=x+s*(.057+.0316*j)
            box((xx,y,z+.074),(.0011,.401,.0008),'reedDark')
            for i in range(12):
                if (i*13+j)%23<2: continue
                yy=y+.164-i*.029
                box((xx+s*.013,yy,z+.0742),(.012,.0039,.0007),'ink')
                box((xx+s*.013,yy+.006,z+.0742),(.0067,.006,.0007),'dark')
domestic()

