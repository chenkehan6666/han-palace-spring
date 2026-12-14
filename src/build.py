import bpy,os,random,math,time,json,gzip,struct,sys
from math import *
from mathutils import Vector,Euler,Matrix
import numpy as np
from pathlib import Path
base=Path(__file__).resolve().parent
out=base.parent
maps=out/'maps'
random.seed(3477)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
mats={}; records=[]; blocks=[]; floors=[]; collections={}
def M(name,col,rough=.7,metal=0):
    mats[name]=(col,rough,metal)
    return name
for k,c in dict(red='9a3825',dark='643e2a',wood='aa683c',gold='e4b566',jade='32786f',blue='2f4b59',tile='405052',ridge='637775',plaster='e8d9bd',stone='cdc6b4',paper='f4e6c8',silk='f8cf86',porcelain='c4ded4',ink='232321',yard='c4b8a0',soil='87785a',deck='926144',pond='428078',lamp='ffcb79',cliff='858478',basewall='988e7c',clothSage='91b6ac',clothIvory='eddfbd').items():
    M(k,'#'+c,.28 if k in ('gold','porcelain') else .47 if k in ('red','dark','wood','jade','tile','pond') else .78,.68 if k=='gold' else 0)
TEX=['','wood_table_001','grey_plaster','slate_floor_02','brown_mud_leaves_01','rock_face','stone_tiles_02','weathered_brown_planks','sandstone_blocks_05','lotus_tapestry','cloud_damask','river_silk']
def tex(m):
    if m.startswith('silk_carpet') or m=='BrocadeRug':return 9
    if m in ('silk_oxblood','silk_indigo','clothIvory','clothSage','silk_ochre','FeltSatin','SilkenBorder','SatinEmbroidered','Damask','SilkBolt','silk_green','silk_bolt','silk_red','NeedleworkSilk','silk_work','silk_peach'):return 10
    if m=='silk_screen':return 11
    if m in ('red','dark','wood','jade','blue','reedDark','pinePaint','cedar') or any(n in m.lower() for n in ['timber','walnut','mahogany','lacquer','woodgrain','rosewood','ebony']):return 1
    if m in ('paper','ricePaper','silk','reedSilk','ochre','clothSage','clothIvory') or 'cloth' in m or 'Silk' in m or 'silk_' in m:return 2
    if m.startswith('Paver'):return 2
    if m in ('tile','ridge','stone','plaster','GlazedPan','GlazedCover'):return 2
    if 'rock' in m.lower() or 'bark' in m.lower() or 'limestone' in m.lower():return 5
    return dict(yard=3,soil=4,cliff=5,terrace=6,deck=7,basewall=8).get(m,0)
uvscale=[1,1.22,1.25,3.8,2.8,2.6,3.6,2.5,2.8,1,.49,1]
def rgb(c):
    return [((i/255+.055)/1.055)**2.4 for i in bytes.fromhex(c.strip('#'))[:3]]
blm={};imgs={}
def material(m):
    if m in blm:return blm[m]
    col,r,mt=mats[m]; c=rgb(col)
    t=tex(m)
    ma=blm[m]=bpy.data.materials.new(m);ma.use_nodes=True;ma.diffuse_color=(*c,1)
    nt=ma.node_tree;N=nt.nodes.new;L=nt.links.new
    p=nt.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1)
    p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=mt
    if t in (9,10,11):
        p.inputs['Sheen Weight'].default_value=.22 if t!=11 else .11
        p.inputs['Sheen Roughness'].default_value=.67
    if 'lacquer' in m.lower() or m in ('celadon_glaze','porcelain','QinLacquer','BronzeGlass'):
        p.inputs['Coat Weight'].default_value=.24
        p.inputs['Coat Roughness'].default_value=.18
    if m in ('ricePaper','WindowSilk'):
        p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=.36
    if m in ('porcelain','celadon_glaze'):
        p.inputs['IOR'].default_value=1.51
        p.inputs['Subsurface Weight'].default_value=.08
        p.inputs['Subsurface Scale'].default_value=.004
    if m=='lamp':
        p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=2
    if m=='pond':
        p.inputs['Transmission Weight'].default_value=.48;p.inputs['IOR'].default_value=1.333;p.inputs['Roughness'].default_value=.13
        noise=N('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=88;noise.location=(-650,0)
        b=N('ShaderNodeBump');b.inputs['Strength'].default_value=.22;b.inputs['Distance'].default_value=.03;b.location=(-350,0);L(noise.outputs[0],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal'])
    if t:
        for j,k in enumerate(('Diffuse','nor_gl')):
            path=maps/(TEX[t]+'_'+k+'.jpg')
            if not path.exists():continue
            q=N('ShaderNodeTexImage');q.location=(-950,300-j*400);q.image=bpy.data.images.load(str(path),check_existing=True)
            if j:
                q.image.colorspace_settings.name='Non-Color'
                b=N('ShaderNodeNormalMap');b.location=(-550,-100);b.inputs[0].default_value=.5;L(q.outputs[0],b.inputs[1]);L(b.outputs[0],p.inputs['Normal'])
            else:
                if t in (9,11):
                    L(q.outputs[0],p.inputs[0]);continue
                b=N('ShaderNodeMixRGB');b.location=(-550,300);b.blend_type='MULTIPLY';b.inputs[0].default_value=.68;b.inputs[1].default_value=(*[v*1.47 for v in c],1);L(q.outputs[0],b.inputs[2]);L(b.outputs[0],p.inputs[0])
    # Micro-roughness in metres. Use local position so dragging an object keeps its patina.
    fired=m in ('porcelain','celadon_glaze','CeladonRim','WhitePorcelain')
    polish=mt>.4 or 'lacquer' in m.lower() or m in ('ivory','ebony','tea_liquid','Cinnabar','MineralGreen','Gamboge')
    if t==1 or fired or polish:
        coord=N('ShaderNodeTexCoord');coord.location=(-1310,-660)
        pat=N('ShaderNodeTexNoise');pat.location=(-920,-740)
        pat.inputs['Scale'].default_value=145 if fired else 57 if mt>.4 else 33
        pat.inputs['Detail'].default_value=4.5;pat.inputs['Roughness'].default_value=.66
        L(coord.outputs['Object'],pat.inputs['Vector'])
        limits=N('ShaderNodeMapRange');limits.location=(-510,-720)
        variance=.25 if mt>.4 else .115 if fired else .17
        limits.inputs['To Min'].default_value=max(.07,r-variance*.51)
        limits.inputs['To Max'].default_value=r+variance*.69
        L(pat.outputs['Fac'],limits.inputs['Value']);L(limits.outputs[0],p.inputs['Roughness'])
        if not t:
            grain=N('ShaderNodeBump');grain.location=(-268,-470)
            grain.inputs['Strength'].default_value=.125 if fired else .19
            grain.inputs['Distance'].default_value=.00033 if fired else .00048
            L(pat.outputs['Fac'],grain.inputs['Height']);L(grain.outputs[0],p.inputs['Normal'])
    return ma
def zone(name):
    global coll
    if name not in collections:
        collections[name]=bpy.data.collections.new(name);sc.collection.children.link(collections[name])
    coll=collections[name]
def group(name,mass=0,hinge=None):
    global V,F,I,S
    V=[];F=[];I=[];S=[]
    records.append((name,coll,mass,hinge,V,F,I,S))
def mesh(verts,faces,mat,smooth=False):
    off=len(V);V.extend(verts)
    for f in faces:
        if len(f)<3:continue
        F.append(tuple(off+i for i in f));I.append(mat);S.append(smooth)
cube=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
cf=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(center,size,mat,rot=(0,0,0)):
    A=rot if isinstance(rot,Matrix) else Euler(rot).to_matrix()
    C=Vector(center);a,b,c=[v*.5 for v in size]
    if records[-1][2] and min(a,b,c)>.006:
        size=(a,b,c);w=min(.005,min(size)*.275)
        vs=[];fs=[];look={}
        for j,pt in enumerate(cube):
            for ax in range(3):
                pos=[pt[k]*(size[k]-(0 if ax==k else w)) for k in range(3)]
                vs.append(tuple(C+A@Vector(pos)))
                look[pt,ax]=len(vs)-1
            f=[3*j,3*j+1,3*j+2]
            fs.append(f if pt[0]*pt[1]*pt[2]>0 else f[::-1])
        for f in cf:
            axis=next(k for k in range(3) if len(set(cube[i][k] for i in f))==1)
            fs.append([3*i+axis for i in f])
            for l,i in enumerate(f):
                j=f[(l+1)%4]
                other=next(k for k in range(3) if cube[i][k]==cube[j][k] and k!=axis)
                if axis<other:fs.append([3*j+axis,3*i+axis,3*i+other,3*j+other])
        mesh(vs,fs,mat)
    else:mesh([tuple(C+A@Vector((i*a,j*b,k*c))) for i,j,k in cube],cf,mat)
def beam(p1,p2,width,height,mat):
    a=Vector(p1);b=Vector(p2);d=b-a
    if d.length<1e-6:return
    box((a+b)*.5,(d.length,width,height),mat,d.to_track_quat('X','Z').to_matrix())
def rod(p1,p2,radius,mat,n=10,r2=None):
    a=Vector(p1);b=Vector(p2);d=b-a
    if d.length<1e-6:return
    Q=d.to_track_quat('Z','Y');u=Q@Vector((1,0,0));v=Q@Vector((0,1,0))
    vs=[tuple(c+r*(u*cos(i*tau/n)+v*sin(i*tau/n))) for c,r in ((a,radius),(b,radius if r2 is None else r2)) for i in range(n)]
    mesh(vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat,True)
    mesh(vs,[tuple(reversed(range(n))),tuple(range(n,2*n))],mat)
def ball(center,radii,mat,n=10,rings=6):
    a,b,c=center;rx,ry,rz=radii if hasattr(radii,'__len__') else [radii]*3
    vs=[(a,b,c-rz)];fs=[]
    for j in range(1,rings):
        p=pi*(j/rings-.5)
        for i in range(n):
            t=tau*i/n;vs.append((a+rx*cos(t)*cos(p),b+ry*sin(t)*cos(p),c+rz*sin(p)))
            u=1+(j-1)*n+i;v=1+(j-1)*n+(i+1)%n
            fs.append((0,v,u) if j==1 else (u-n,v-n,v,u))
            if j==rings-1:fs.append((u,v,1+n*(rings-1)))
    vs.append((a,b,c+rz));mesh(vs,fs,mat,True)
def block(x,y,z,w,d,h,walk=True):blocks.append([x,y,z,w,d,h,walk])
def floor(x,y,z,w,d):
    floors.append([x,y,z,w,d]);block(x,y,z-.14,w,d,.28,False)
for module in ('halls','gallery','flora','objects','outer','garden','domestic'):
    path=base/(module+'.py')
    if path.exists():exec(compile(path.read_text(),str(path),'exec'),globals())
print('Generated',len(records),'groups',flush=True)
data=[];chunks=[];mids=list(mats);ij={k:i for i,k in enumerate(mids)}
# Voxel occupancy for baked ambient light. Two neighbourhood radii, surface facing sample offset.
G=np.zeros((380,240,64),dtype=np.float32)
def idx(ar):
    ar=np.clip(((ar+[38,24,2])*5).astype('i'),[0,0,0],[379,239,63])
    return tuple(ar.T)
for name,co,kg,piv,vs,fs,mi,sm in records:
    if len(vs) and not kg and not piv and name!='Water':
        v=np.asarray(vs,dtype='f');G[idx(v)]=1
for cx,cy,cz,w,d,h,walk in blocks:
    if h<.2:continue
    a,b,c=idx(np.array([cx-w/2,cy-d/2,cz-h/2]));e,f,g=idx(np.array([cx+w/2,cy+d/2,cz+h/2]))
    G[a:e+1,b:f+1,c:g+1]=1
def blur(g,rad):
    for axis in range(3):
        g=g.swapaxes(axis,0); s=np.pad(g,((rad+1,rad),(0,0),(0,0)),mode='edge').cumsum(0)
        g=((s[2*rad+1:]-s[:-2*rad-1])/(2*rad+1)).swapaxes(axis,0)
    return g
A=blur(G,2);B=blur(blur(G,5),5);del G
def build(rec):
    name,co,kg,piv,vs,fs,mi,sm=rec
    if not fs:return
    pos=np.array(vs,dtype='f');lo=pos.min(0);hi=pos.max(0);mid=(lo+hi)*.5;span=hi-lo
    if not np.isfinite(pos).all():raise ValueError(name)
    me=bpy.data.meshes.new(name);ob=bpy.data.objects.new(name,me);co.objects.link(ob);ob.location=mid
    me.from_pydata((pos-mid).tolist(),[],fs)
    local=list(dict.fromkeys(mi));di={k:i for i,k in enumerate(local)}
    for m in local:me.materials.append(material(m))
    pi0=np.array([di[m] for m in mi],dtype=np.int32)
    me.polygons.foreach_set('material_index',pi0);me.polygons.foreach_set('use_smooth',np.array(sm,dtype=bool));me.update()
    if kg:
        ob['mass_kg']=float(kg)
        bv=ob.modifiers.new('Hand-worn edges','BEVEL');bv.width=.0006;bv.segments=3;bv.limit_method='ANGLE';bv.angle_limit=.57
        bv.harden_normals=True
    if piv:ob['hinge']=piv
    def get(src,key,n=1,dtype='f'):
        a=np.empty(len(src)*n,dtype);src.foreach_get(key,a)
        return a if n==1 else a.reshape(-1,n)
    iv=get(me.loops,'vertex_index',dtype='i');p=pos[iv]
    poly=np.repeat(np.arange(len(fs)),get(me.polygons,'loop_total',dtype='i'))
    no=get(me.polygons,'normal',3)[poly];vn=get(me.vertices,'normal',3)[iv]
    N=np.where(np.array(sm)[poly,None],vn,no)
    i=np.array([ij[m] for m in local])[pi0[poly]]
    ax=np.abs(no).argmax(1);uv=np.stack((np.where(ax==0,p[:,1],p[:,0]),np.where(ax==2,p[:,1],p[:,2])),1)
    uv/=np.array([uvscale[tex(m)] for m in local])[pi0[poly],None]
    textures=np.array([tex(m) for m in local])[pi0[poly]]
    if 1 in textures:
        k=(textures==1)&(ax!=2)
        uv[k,0],uv[k,1]=uv[k,1].copy(),uv[k,0].copy()
    for k in (9,11):
        f=textures==k
        if f.any():
            pts=p[f][:,[0,1 if k==9 else 2]]
            uv[f]=.001+.998*(pts-pts.min(0))/np.maximum(.0001,pts.max(0)-pts.min(0))
    me.uv_layers.new(name='Planar').data.foreach_set('uv',uv.ravel())
    if name=='Water':return
    me.calc_loop_triangles();ix=get(me.loop_triangles,'loops',3,'i').ravel()
    q=p+N*.23
    occ=np.clip(1-.53*A[idx(q)]-.72*B[idx(p+N*.64)],.29,1)
    if kg or piv:occ=.88+occ*.12
    # 16 bytes per corner: position, normal, AO, UV and palette ID
    buf=np.empty((len(p),16),dtype='u1')
    buf[:,:6]=np.rint((p-lo)/np.maximum(span,1e-6)*65535).astype('<u2').view('u1')
    buf[:,6:9]=np.rint(N*127).astype('i1').view('u1')
    buf[:,9]=np.rint(occ*255)
    buf[:,10:14]=np.rint(uv*512).astype('<i2').view('u1')
    buf[:,14:]=i.astype('<u2').view('u1').reshape(-1,2)
    chunks.append(buf[ix].tobytes())
    data.append([ob.name,mid.tolist(),span.tolist(),len(ix),kg,piv,co.name])
for j,rec in enumerate(records):
    build(rec);records[j]=None
    if j%50==0:print(j,rec[0],flush=True)
with gzip.open(out/'palace.bin.gz','wb',compresslevel=5) as fo:
    for ch in chunks:fo.write(ch)
(out/'palace.json').write_text(json.dumps(dict(objects=data,colliders=blocks,floors=floors,textures=TEX,materials=[[m,*mats[m],tex(m)] for m in mids]),ensure_ascii=False,separators=(',',':')))
print('triangles',sum(o[3] for o in data)//3,'moving',sum(bool(o[4]) for o in data),flush=True)
# Initial transforms correspond to the WebGL tour, saved as editable hinges.
bpy.context.view_layer.update()
kin=[];active=[]
for obj in list(sc.objects):
    if 'hinge' in obj:
        x,y,s,a=obj['hinge']
        pivot=Vector((x,y,0 if s else 4.04))
        delta=obj.location-pivot
        obj.data.transform(Matrix.Translation(delta));obj.location=pivot
        obj.rotation_euler.z=s*a
        con=obj.constraints.new('LIMIT_ROTATION');con.owner_space='LOCAL'
        con.use_limit_x=con.use_limit_y=con.use_limit_z=True
        con.min_x=0 if s else -.88;con.max_x=0 if s else .88
        con.min_z=min(0,s*1.48);con.max_z=max(0,s*1.48)
        kin.append(obj)
    if 'mass_kg' in obj:active.append(obj)
    if obj.name.startswith(('Paving_','Dais','South_bay','North_bay','Carved_balustrade','Folding_screens')):kin.append(obj)
def rigid(obs,mode):
    if not obs:return
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs:ob.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.rigidbody.objects_add(type=mode)
    for ob in obs:
        r=ob.rigid_body
        if not r:continue
        r.friction=.65;r.restitution=.06;r.use_margin=True;r.collision_margin=.001
        if mode=='ACTIVE':
            r.mass=ob['mass_kg'];r.collision_shape='BOX';r.use_deactivation=True;r.use_start_deactivated=True
        else:r.collision_shape='MESH'
rigid(kin,'PASSIVE');rigid(active,'ACTIVE')
bpy.ops.object.select_all(action='DESELECT')
world=sc.world=bpy.data.worlds.new('春晓 • Daybreak');world.use_nodes=True
nt=world.node_tree;im=nt.nodes.new('ShaderNodeTexEnvironment');im.image=bpy.data.images.load(str(next(maps.glob('*.hdr'))));im.location=(-540,0)
nt.links.new(im.outputs[0],nt.nodes['Background'].inputs[0]);nt.nodes['Background'].inputs[1].default_value=.48
sun=bpy.data.lights.new('晨曦','SUN');sun.energy=4.5;sun.color=(1,.79,.54);sun.angle=.065
o=bpy.data.objects.new('晨曦',sun);sc.collection.objects.link(o);o.rotation_euler=Vector((-14,8,-10)).to_track_quat('-Z','Y').to_euler()
for name,eye,target,lens in [('01 秋千',(27.86,-12.68,1.64),(28,-8.5,2.48),24),('02 御沟',(22.9,-8.5,1.8),(10.5,-.6,2.3),24),('03 赏花',(13.9,-2,1.68),(10,1.1,1.48),28),('04 乐舞',(2,-16,2.04),(2,-7,2.06),24),('05 弈棋',(-3.4,6.5,2.36),(-1.65,9.12,1.35),32),('06 写照',(-23.8,5.45,2.25),(-21.7,8.35,1.37),29),('07 鸟瞰',(11,-38,28),(0,0,0),30),('08 织绣',(-4.21,7.8,2.16),(-5.42,9.6,1.44),30)] :
    ca=bpy.data.cameras.new(name);ca.lens=lens;o=bpy.data.objects.new(name,ca);sc.collection.objects.link(o);o.location=eye;o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    if name.startswith('02'):sc.camera=o
    if name[:2] in ('03','05','06','08'):
        ca.dof.use_dof=True;ca.dof.focus_distance=(Vector(target)-Vector(eye)).length;ca.dof.aperture_fstop=3.6;ca.dof.aperture_blades=9
for name,eye,target,lens in [
 ('09 琴弦',(.498,-8.958,1.906),(-.381,-7.84,1.417),57),
 ('10 画案',(-20.447,6.83,1.574),(-21.236,7.704,1.232),55),
 ('11 妆奁',(19.36,6.955,1.856),(18.525,7.793,1.387),55),
 ('12 棋子',(-1.924,7.693,1.736),(-1.31,8.375,1.29),61)]:
    ca=bpy.data.cameras.new(name);ca.lens=lens
    ca.dof.use_dof=True;ca.dof.focus_distance=(Vector(target)-Vector(eye)).length;ca.dof.aperture_fstop=3.1;ca.dof.aperture_blades=9
    o=bpy.data.objects.new(name,ca);sc.collection.objects.link(o);o.location=eye;o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
import bpy
def light_rooms():
    import bpy
    from mathutils import Vector
    s=bpy.context.scene
    def panel(n,pos,dest,w,h,e,col):
        d=bpy.data.lights.new(n,'AREA')
        d.color=col;d.energy=e;d.shape='RECTANGLE';d.size=w;d.size_y=h
        ob=bpy.data.objects.new(n,d);s.collection.objects.link(ob);ob.location=pos
        ob.rotation_euler=(Vector(dest)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    for x,y,scale in [(-20,8,1),(0,9,1),(20,8,1),(2,-7,.53)]:
        panel('南窗 · 绢帘透光',(x-1.6,y-2.86,2.92),(x-.4,y+.46,1.24),4.15,1.85,234*scale,(1,.825,.643))
        panel('天光 · 东侧',(x+4.45,y-.06,3.31),(x+1,y,1.14),3.14,2.013,156*scale,(.78,.875,1))
        panel('檐下反光',(x-4.92,y+2,3.15),(x-2,y-.42,1.2),2.28,1.7,94*scale,(1,.883,.718))
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('06'))
light_rooms()
sc.render.engine='CYCLES';sc.cycles.samples=64;sc.cycles.use_denoising=True
sc.render.resolution_x=2560;sc.render.resolution_y=1440;sc.view_settings.look='AgX - Medium High Contrast'
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            r=a.spaces.active.region_3d;r.view_distance=39;r.view_location=(0,0,1);r.view_rotation=Vector((6,35,-21)).to_track_quat('-Z','Y')
            a.spaces.active.overlay.show_overlays=False;a.spaces.active.shading.color_type='MATERIAL'
bpy.ops.file.pack_all()
for im in bpy.data.images:
    if im.packed_file:
        im.filepath_raw='//maps/'+os.path.basename(im.filepath)
        for pf in im.packed_files:pf.filepath=im.filepath
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'HanPalace.blend'),compress=True)


