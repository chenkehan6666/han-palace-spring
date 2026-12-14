import {roomShading} from './room.js'
import {installRide} from './ride.js'
import {installVanity} from './vanity.js'
import {installMusic} from './zither.js'
import {installStitch} from './stitch.js'
import {installInk as installPaint,installAlbum} from './ink.js'
import * as T from 'three';
import * as C from 'cannon-es';
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js';
import {Reflector} from 'three/addons/objects/Reflector.js';
import {Water} from 'three/addons/objects/Water.js';
const $=s=>document.querySelector(s), touch=matchMedia('(pointer:coarse)').matches;
const V=T.Vector3, vec=(x,y,z)=>new V(x,z,-y), cv=v=>new C.Vec3(v.x,v.y,v.z), clamp=T.MathUtils.clamp;
let scene=new T.Scene(), camera=new T.PerspectiveCamera(61,1,.043,260), render, clock={value:0},water, sun,sky, dirty=1;
const world=new C.World({gravity:new C.Vec3(0,-9.81,0),allowSleep:true});
world.broadphase=new C.SAPBroadphase(world);world.solver.iterations=12;
world.defaultContactMaterial.friction=.61; world.defaultContactMaterial.restitution=.075;
let D,moves=[],gates=[],pickables=[],surfaces=[],shaders=[],wood=[],swing,drag=null,flying=false,pan=null;
function info(p,s){$('#bar').style.width=p+'%';$('#progress').textContent=s}
let toastTimer;
function toast(s){$('#toast').textContent=s;$('#toast').style.opacity=1;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('#toast').style.opacity=0,1900)}
function resize(){
 camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();render.setSize(innerWidth,innerHeight);
 render.setPixelRatio(Math.min(devicePixelRatio,touch?1.15:1.45,Math.sqrt(1710000/(innerWidth*innerHeight))));
}
let lite=new URLSearchParams(location.search).has('lite');
const room=roomShading(T,moves,touch,lite);
async function loadTwice(load){
 try{return await load('')}catch(first){
  await new Promise(resolve=>setTimeout(resolve,400));
  return load('?retry=1')
 }
}
async function required(url){
 const r=await fetch(url);
 if(!r.ok)throw new Error('未能加载 '+url);
 return r;
}
async function start(){
 // A high-power multisampled context may be refused even when basic WebGL 2 is available.
 let canvas=document.createElement('canvas'),ctx=canvas.getContext('webgl2',{antialias:true,powerPreference:'high-performance'});
 if(!ctx){
  canvas=document.createElement('canvas');ctx=canvas.getContext('webgl2',{antialias:false,powerPreference:'default'});
  lite=true;
 }
 if(!ctx)throw new Error('NO_WEBGL2');
 render=new T.WebGLRenderer({canvas,context:ctx,antialias:ctx.getContextAttributes().antialias});
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();toast('图形加速中断，尝试恢复三维场景')});
 canvas.addEventListener('webglcontextrestored',()=>{render.shadowMap.needsUpdate=true;toast('已恢复三维漫游')});
 document.body.prepend(render.domElement);resize();window.addEventListener('resize',resize);
 render.shadowMap.enabled=true;render.shadowMap.type=T.PCFSoftShadowMap;render.shadowMap.autoUpdate=false;
 render.toneMapping=T.ACESFilmicToneMapping;render.toneMappingExposure=1.02;
 scene.fog=new T.FogExp2(0xb5c5c5,.007);
 sun=new T.DirectionalLight(0xffe4c7,3.65);sun.position.copy(vec(22,-32,23));sun.castShadow=true;
 sun.shadow.mapSize.setScalar(touch||lite?2048:4096);Object.assign(sun.shadow.camera,{left:-36,right:36,bottom:-29,top:29,near:.5,far:110});sun.shadow.camera.updateProjectionMatrix();
 sun.shadow.normalBias=.021;sun.shadow.bias=-.00012;
 scene.add(sun,new T.HemisphereLight(0xfff5e5,0xffdfc3,.66));
 info(9,'铺陈山水');
 D=await loadTwice(async q=>(await required('palace.json?v=17'+(q?'&retry=1':''))).json());
 const tl=new T.TextureLoader();
 let parts=0,downloaded=0,total=0;
 const report=()=>{
  if(document.body.classList.contains('gallery'))return;
  const fraction=downloaded/Math.max(total,1);
  info(9+Math.round(parts*17/(D.textures.length*2-1)+Math.min(1,fraction)*30),
   downloaded?'载入宫苑　'+(downloaded/1048576).toFixed(1)+(total?' / '+(total/1048576).toFixed(1):'')+' MB':'加载三维模型与材质')
 };
 const advance=()=>{parts++;report()};
 let raw=loadTwice(async q=>{
  const response=await required('palace.bin.gz?v=17'+(q?'&retry=1':''));
  total=Number(response.headers.get('content-length'))||0;downloaded=0;
  let a;
  if(response.body?.getReader){
   const reader=response.body.getReader(),chunks=[];let tick=0;
   while(true){let {value,done}=await reader.read();if(done)break;
    chunks.push(value);downloaded+=value.length;
    const now=performance.now();if(now-tick>110){tick=now;report()}
   }
   if(downloaded>total)total=downloaded;
   report();a=await new Blob(chunks).arrayBuffer()
  }else a=await response.arrayBuffer();
  const data=new Uint8Array(a)[0]===31?await new Response(new Blob([a]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():a;
  if(data.byteLength!==D.objects.reduce((n,o)=>n+o[3]*16,0))throw Error('模型文件不完整');
  return data;
 });
 initSunlight();
 const loadTex=async(i,n)=>{
 const t=await loadTwice(q=>tl.loadAsync('maps/'+D.textures[i]+(n?'_nor_gl.jpg':'_Diffuse.jpg')+q)).catch(()=>null);
 advance();if(!t)return null;
 t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;if(!n)t.colorSpace=T.SRGBColorSpace;return t};
 for(const [a,b] of [[0,9],[20,8],[-20,8],[2,-7]]){
 let l=new T.PointLight(0xffcf95,6,6,1.85);l.position.copy(vec(a-1.8,b-.4,3.1));scene.add(l)}
 let maps=D.textures.map(async (s,i)=>i?Promise.all([loadTex(i,false),loadTex(i,true)]):[null,null]);
 const hdr=loadTwice(q=>new HDRLoader().loadAsync('maps/kloofendal_48d_partly_cloudy_puresky.hdr'+q)).catch(()=>null).finally(advance);
 const [geom,env,tx]=await Promise.all([raw,hdr,Promise.all(maps)]);
 if(env){env.mapping=T.EquirectangularReflectionMapping;scene.background=scene.environment=env}
 else {scene.background=new T.Color(0xb7d4eb);scene.add(new T.HemisphereLight(0xfff8ed,0xe6d6c7,.8))}
 if(!env||tx.slice(1).some(pair=>!pair[0]||!pair[1]))setTimeout(()=>toast('个别材质未加载，仍可自由行走'),1200);
 scene.environmentIntensity=.51;scene.backgroundIntensity=.79;scene.backgroundBlurriness=.032;
 info(57,'安放梁柱与器物');await new Promise(r=>setTimeout(r,30));
 const palette=D.materials.map(([m,col,r,mt,t])=>{
 let c=new T.Color(col);if(m==='lamp')c.multiplyScalar(2.5);if(t===9||t===11)c.set(0xffffff);
 return [c.r,c.g,c.b,r,mt,m.startsWith('leaf')?1:m.startsWith('cloth')?2:m==='ricePaper'||m==='WindowSilk'?3:0,t]});
 function mat(i){
 if(shaders[i])return shaders[i];
 const m=new T.MeshStandardMaterial({side:T.DoubleSide,vertexColors:true,map:tx[i][0],normalMap:tx[i][1],normalScale:new T.Vector2(i===2?.258:.48,i===2?.258:.48)});
 m.onBeforeCompile=s=>{
 s.uniforms.uTime=clock;
 s.vertexShader='attribute vec3 props; varying vec3 details;uniform float uTime;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
 details=props;
 if(props.z>.5 && props.z<2.5){
 vec3 wp=(modelMatrix*vec4(position,1.)).xyz;
 float w=sin(wp.x*1.12+wp.z*.59+uTime*1.36)+.35*sin(wp.y*3.8+uTime*2.5+wp.z*1.36);
 if(props.z<1.5) transformed.xz+=vec2(.028,.018)*w*clamp(wp.y*.6,.08,1.);
 else transformed.z+=.038*w*clamp((3.5-wp.y)*.55,0.,1.);
 }`);
 s.fragmentShader=s.fragmentShader.replace("#include <fog_fragment>",`#include <fog_fragment>
 gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor,smoothstep(70.,140.,vFogDepth)*.89);`);
 let albedo=tx[i][0]?'vec3 fiber=texture2D(map,vMapUv).rgb;':'vec3 fiber=vec3(.35);';
 if(tx[i][0])albedo+=[9,11].includes(i)?'diffuseColor.rgb *= fiber;':i===1?'diffuseColor.rgb *= .24 + fiber * 2.64;':'diffuseColor.rgb *= .36 + fiber * 1.87;';
 s.fragmentShader='varying vec3 details;\n'+s.fragmentShader
 .replace('#include <map_fragment>',albedo)
 .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(details.x+(fiber.g-.35)*.152,.095,.98);')
 .replace('#include <metalnessmap_fragment>','float metalnessFactor=details.y;')
 .replace('#include <opaque_fragment>',`if(details.z>2.5)outgoingLight+=diffuseColor.rgb*vec3(.37,.31,.24);
 if(details.z>.5&&details.z<1.5)outgoingLight+=diffuseColor.rgb*vec3(.178,.194,.129);
 #include <opaque_fragment>`);
 if((i===0||i===1)&&tx[2][0]&&!lite){
  // Object-space grain stays with the ceramic or wood as it is picked up.
  s.uniforms.wear={value:tx[2][0]};
  s.vertexShader='varying vec2 wearUv;\n'+s.vertexShader.replace('details=props;', 'details=props;wearUv=(position.xy+position.z*vec2(.712,-.894))*2.63;');
  s.fragmentShader='uniform sampler2D wear;varying vec2 wearUv;\n'+s.fragmentShader.replace('float roughnessFactor=clamp(details.x+(fiber.g-.35)*.152,.095,.98);',`
   float grain=texture2D(wear,wearUv).g;
   float variation=clamp(1.5*(grain-texture2D(wear,wearUv*.31).g),-.28,.28);
   float roughnessFactor=clamp(details.x+(fiber.g-.35)*.152+.37*variation,.095,.98);
   diffuseColor.rgb*=1.+variation*(.31+.43*details.y);
  `);
 }
 room.patch(s);
 };return shaders[i]=m;
 }
 const u=new Uint16Array(geom),sn=new Int8Array(geom),by=new Uint8Array(geom),iv=new Int16Array(geom);
 let offset=0;const glassID=D.materials.findIndex(a=>a[0]==='BronzeGlass');
 for(const [name,mid,span,num,mass,piv,zone] of D.objects){
 const group=new T.Group();group.name=name;group.position.copy(vec(...mid));group.userData={zone};scene.add(group);
 let batches=new Map();const glass=new T.Box3();
 for(let k=offset;k<offset+num;k++){
 const t=palette[u[k*8+7]][6];let b=batches.get(t);if(!b){b={n:0};batches.set(t,b)}b.n++}
 for(let b of batches.values()){b.a=new Float32Array(b.n*14);b.p=0}
 for(let k=offset;k<offset+num;k++){
 const j=k*8,h=k*16,c=palette[u[j+7]],b=batches.get(c[6]),a=b.a,p=b.p,occ=by[h+9]/255;
 a[p]=(u[j]/65535-.5)*span[0];a[p+1]=(u[j+2]/65535-.5)*span[2];a[p+2]=-(u[j+1]/65535-.5)*span[1];
 if(u[j+7]===glassID)glass.expandByPoint(new V(a[p],a[p+1],a[p+2]));
 a[p+3]=sn[h+6]/127;a[p+4]=sn[h+8]/127;a[p+5]=-sn[h+7]/127;
 a[p+6]=iv[j+5]/512;a[p+7]=iv[j+6]/512;
 a[p+8]=c[0]*occ;a[p+9]=c[1]*occ;a[p+10]=c[2]*occ;
 a[p+11]=c[3];a[p+12]=c[4];a[p+13]=c[5];b.p+=14;
 }
 offset+=num;
 for(let [t,b] of batches){
 let g=new T.BufferGeometry(), buf=new T.InterleavedBuffer(b.a,14);
 for(let [k,s,o] of [['position',3,0],['normal',3,3],['uv',2,6],['color',3,8],['props',3,11]])g.setAttribute(k,new T.InterleavedBufferAttribute(buf,s,o));
 const mesh=new T.Mesh(g,mat(t));mesh.castShadow=!name.includes('Scattered');mesh.receiveShadow=true;group.add(mesh);surfaces.push(mesh);
 if(mass||piv)pickables.push(mesh)
 }
 if(!glass.isEmpty())fitMirror(group,glass);
 const size=new V(span[0],span[2],span[1]);
 if(mass){
 let body=makeBody(group.position,size,mass);body.sleep();let o={body,group,size,home:group.position.clone(),name};group.userData.obj=o;moves.push(o);
 }else if(piv){
 let [x,y,sign,angle]=piv,anchor=vec(x,y,sign?0:4.04),delta=group.position.clone().sub(anchor);
 let o={anchor,delta,sign,angle,target:angle,home:angle,vel:0,group,size,name};
 if(sign){o.body=makeBody(group.position,size,0);o.body.type=C.Body.KINEMATIC;gates.push(o)}else swing=o;
 group.userData.obj=o;pose(o)
 }
 }
 for(const [x,y,z,w,d,h,walk] of D.colliders){
 const b=makeBody(vec(x,y,z),new V(w,h,d),0);b.collisionFilterGroup=walk?1:2}
 const ground=makeBody(new V(0,-1.31,0),new V(300,.3,300),0);ground.collisionFilterGroup=2;
 info(83,'点亮晨光');pond();air();incense();controls();setupFilm();jump(clamp(parseInt(location.hash.slice(1),10)||0,0,8),new URLSearchParams(location.search).has('detail')?1:0);setupActions();await new Promise(r=>setTimeout(r,28));
 windowLight();render.shadowMap.needsUpdate=true;film();$('#wait').style.opacity=0;setTimeout(()=>$('#wait').remove(),620);
 window.palace={routeTo,routeState,valid,moves,gates,swing,camera,scene,render,world,jump,reset,water};requestAnimationFrame(loop);
}
// A shadowed, warm wash of light from each open front bay. Only the closest
// interior is illuminated this way, with shadows updated when the room changes.
let bounce,bounceKey=null;
function initSunlight(){
 bounce=new T.SpotLight(0xffdfb2,0,10.7,1.15,.82,1.55);
 bounce.castShadow=true;bounce.shadow.mapSize.setScalar(touch?512:1024);
 Object.assign(bounce.shadow.camera,{near:.28,far:12});
 bounce.shadow.normalBias=.0032;bounce.shadow.bias=-.00015;
 bounce.shadow.intensity=.92;
 scene.add(bounce,bounce.target)
}
function windowLight(){
 const p=camera.position;
 const key=p.y>4.75?null:p.x>-5.8&&p.x<9.7&&p.z>2.0&&p.z<12.42?4:
 (p.z<-2&&p.z>-14.7?Math.abs(p.x)<9.35?5:Math.abs(p.x+20)<7.18?7:Math.abs(p.x-20)<7.18?3:null:null);
 room.update(key,dirty,clock.value);
 if(key===bounceKey)return;
 bounceKey=key;
 if(!key){bounce.intensity=0;return}
 const [x,y,z,u,v,lux]=({
 3:[19.68,5.01,3.1,20.6,8.76,24],
 4:[.89,-10.23,3.48,.15,-7.34,10.5],
 5:[.52,5.31,3.26,-2.83,9.05,30.5],
 7:[-19.49,4.83,3.09,-21.85,7.89,25.5]
 })[key];
 bounce.position.copy(vec(x,y,z));bounce.target.position.copy(vec(u,v,.65));
 bounce.intensity=lux;
 dirty=2;render.shadowMap.needsUpdate=true;
}
let reflecting=false;
function fitMirror(group,glass){
 if(glass.isEmpty()||!render.extensions.has('EXT_color_buffer_float'))return;
 const size=glass.getSize(new V()),mid=glass.getCenter(new V());
 const mirror=new Reflector(new T.CircleGeometry(size.x*.498,64),{
  textureWidth:touch?384:704,textureHeight:touch?384:704,multisample:0,color:0xd7bd8c,clipBias:.001
 });
 mirror.position.set(mid.x,mid.y,glass.max.z+.0018);
 let lastView=-1;
 mirror.material.fragmentShader=mirror.material.fragmentShader.replace(
 'gl_FragColor = vec4( blendOverlay( base.rgb, color ), 1.0 );',
 'gl_FragColor = vec4(.046*color + .59*base.rgb*vec3(1.0,.845,.646),1.);'
 );
 const reflect=mirror.onBeforeRender;
 mirror.onBeforeRender=function(renderer,s,cam,...rest){
  if(reflecting||cam!==camera||clock.value-lastView<(touch?.085:.041)||group.position.distanceToSquared(camera.position)>120)return;
  lastView=clock.value;reflecting=true;
  try{reflect.call(this,renderer,s,cam,...rest)}finally{reflecting=false}
 };
 group.add(mirror)
}
// Board intersections are expressed in board-local metres, so the board itself can move.
let chosenStone=null,stoneRing=null;
const isStone=o=>o?.name?.startsWith('GoStone_');
function clearStone(){chosenStone=null;if(stoneRing)stoneRing.visible=false}
function handleStone(hit){
 const o=hit?.object.parent.userData.obj;
 if(isStone(o)){
  if(chosenStone===o){clearStone();toast('已放回棋子');return true}
  chosenStone=o;routeStop();
  if(!stoneRing){
   stoneRing=new T.Mesh(new T.RingGeometry(.022,.027,36),new T.MeshBasicMaterial({color:0xffcf55,toneMapped:false,side:T.DoubleSide,depthTest:false,transparent:true}));
   stoneRing.rotation.x=-Math.PI/2;stoneRing.renderOrder=22;
  }
  o.group.add(stoneRing);stoneRing.position.y=.009;stoneRing.visible=true;
  toast('点棋盘空交点移子 · 再点棋子取消');return true
 }
 if(!chosenStone)return false;
 if(!o?.name.startsWith('BoardAndGame')){clearStone();return false}
 const local=o.group.worldToLocal(hit.point.clone());
 const x=Math.round(local.x/.04)*.04,z=Math.round(local.z/.04)*.04;
 const q=o.group.quaternion;
 if(Math.max(Math.abs(x),Math.abs(z))>.3601||1-2*(q.x*q.x+q.z*q.z)<.985){
  toast('请点平放棋盘上的交点');return true
 }
 
 const next=o.group.localToWorld(new V(x,o.size.y/2+chosenStone.size.y/2+.00035,z));
 if(moves.some(a=>a!==chosenStone&&isStone(a)&&a.group.position.distanceToSquared(next)<.038*.038)){
  toast('交点已有棋子');return true
 }
 const b=chosenStone.body;
 b.position.copy(cv(next));b.velocity.setZero();b.angularVelocity.setZero();b.quaternion.copy(q);
 b.aabbNeedsUpdate=true;b.sleep();
 chosenStone.group.position.copy(next);chosenStone.group.quaternion.copy(q);clearStone();dirty=1;
 toast('落子 · '+(10+Math.round(x/.04))+' 路 × '+(10-Math.round(z/.04))+' 路');return true
}

function makeBody(pos,size,mass){
 let body=new C.Body({mass,position:cv(pos),shape:new C.Box(new C.Vec3(...size.toArray().map(v=>Math.max(.0012,v*.496)))),linearDamping:.25,angularDamping:.47,allowSleep:true,sleepTimeLimit:.68,sleepSpeedLimit:.08});world.addBody(body);return body}
function pose(o){
 o.group.rotation.set(o.sign?0:o.angle,o.sign?o.angle*o.sign:0,0);
 o.group.position.copy(o.delta).applyQuaternion(o.group.quaternion).add(o.anchor);
 if(o.body){o.body.position.copy(o.group.position);o.body.quaternion.copy(o.group.quaternion);o.body.aabbNeedsUpdate=true}
}
function pond(){
 let n=256,data=new Uint8Array(n*n*4);
 for(let i=0;i<n*n;i++){let a=(i%n)*2*Math.PI/n,b=Math.floor(i/n)*2*Math.PI/n;
 let x=.41*Math.cos(7*a+3*b)+.15*Math.cos(15*a-9*b)+.08*Math.sin(31*a+6*b),y=.49*Math.sin(8*b+2*a)+.25*Math.sin(17*b-4*a)+.14*Math.cos(32*b+7*a);data.set([128+91*x,128+91*y,248,255],4*i)}
 const t=new T.DataTexture(data,n,n);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipMapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;
 water=new Water(new T.PlaneGeometry(12,11),{textureWidth:touch?288:576,textureHeight:touch?288:576,waterNormals:t,sunDirection:sun.position.clone().normalize(),sunColor:0xffeacd,waterColor:0x38695e,distortionScale:.41,fog:true});
 water.rotation.x=-Math.PI/2;water.position.set(18,-.25,8.5);water.material.uniforms.size.value=3.3;water.material.fragmentShader=water.material.fragmentShader.replace('vec3( 0.1 ) + reflectionSample * 0.9','vec3(0.014,0.04,0.037) + reflectionSample * 0.78').replace('float rf0 = 0.3','float rf0 = 0.42');
 const reflect=water.onBeforeRender;let lastReflection=-1;
 water.onBeforeRender=function(...args){if(reflecting||clock.value-lastReflection<(touch?.14:.077))return;lastReflection=clock.value;reflect.apply(this,args)};
 scene.add(water)
}
const petals=[],dummy=new T.Object3D();let petalMesh;
function air(){
 petalMesh=new T.InstancedMesh(new T.SphereGeometry(1,5,3),new T.MeshStandardMaterial({color:0xffcac1}),200);petalMesh.frustumCulled=false;
 for(let i=0;i<200;i++)petals.push([[-13,2],[9.24,-1.1],[21.7,15.65],[-22,9.5],[10.8,-14.8]][i%5].concat([Math.random()*6,Math.random()*6,Math.random()*5]));scene.add(petalMesh);
}
function wind(t){
 water.material.uniforms.time.value=t*.36;
 petals.forEach(([x,z,a,b,c],i)=>{let h=(a+6-(t*(.39+.035*c))%6)%6;
 dummy.position.set(x+b-3.7+(6-h)*.38+.42*Math.sin(t+a),h,z+c-2.5+.36*Math.cos(b+t));dummy.rotation.set(b+t*1.65,c+t,a+t*.86);dummy.scale.set(.017,.007,.033);dummy.updateMatrix();petalMesh.setMatrixAt(i,dummy.matrix)});petalMesh.instanceMatrix.needsUpdate=true
}
let workshop=false,unfixed=[],wasFlying=false;
function workshopToggle(){
 drop();
 workshop=!workshop;
 $('#workshop').classList.toggle('on',workshop);
 if(workshop){
 wasFlying=flying;fly(true);
 toast('构件实验 · 拖动任意模型组合，松手下落，R 复位');
 $('#mode').textContent='构件实验';
 }else{
 reset();fly(wasFlying||!valid(camera.position.x,camera.position.z));
 }
}
function freeGroup(obj){
 if(obj.userData.obj)return obj.userData.obj;
 const box=new T.Box3().setFromObject(obj),size=box.getSize(new V()),pos=obj.position.clone();
 const b=makeBody(pos,size,clamp(size.x*size.y*size.z*45,.16,3400));
 b.collisionFilterGroup=4;b.collisionFilterMask=6;
 const o={body:b,group:obj,size,home:pos,name:obj.name,free:true};
 obj.userData.obj=o;unfixed.push(o);moves.push(o);
 return o;
}
function restore(){
 for(const o of unfixed){
 o.group.position.copy(o.home);o.group.quaternion.identity();delete o.group.userData.obj;
 world.removeBody(o.body);moves.splice(moves.indexOf(o),1);
 }
 unfixed=[]
}
// The rectos of the handscroll have no single vanishing point. Each interior
// offers a work surface, eye-height view and an adjoining bay for comparison.
const lenses={
 3:[[[19.433,6.723,2.155],[18.22,7.88,1.448],46],[[20.11,5.70,2.24],[19.93,8.92,1.63],76]],
 4:[[[.475,-8.96,1.98],[-.362,-7.86,1.36],45],[[1.7,-11.46,2.21],[1.55,-6.65,1.59],71]],
 5:[[[-1.09,7.423,2.508],[-1.305,8.376,1.27],42],[[.63,6.02,2.292],[-2.35,9.44,1.36],70]],
 6:[[[-4.622,8.791,1.96],[-5.38,9.651,1.42],43],[[-3.26,7.165,2.239],[-4.96,10.1,1.54],70]],
 7:[[[-20.5,6.36,2.03],[-21.57,7.89,1.55],51],[[-19.74,5.845,2.27],[-20.68,8.93,1.47],75]]
};
let focal=0;
function switchLens(i,k=0){
 const btn=$('#inspect');
 focal=lenses[i]?k:0;
 btn.hidden=!lenses[i];btn.textContent=(i===3?['看妆奁','看全室','回镜前']:['近看案头','看全室','回到原位'])[focal];
 if(!focal)return;
 let [p,q,fov]=lenses[i][focal-1];
 camera.position.copy(vec(...p));camera.fov=Math.min(84,fov*(innerWidth/innerHeight<.94?1.32:1));camera.updateProjectionMatrix();
 camera.lookAt(vec(...q));yaw=camera.rotation.y;pitch=camera.rotation.x;camera.updateMatrixWorld();
 foot=height(p[0],-p[1]);eye=p[2]-foot;
 if(focal===1&&i===5)toast('点一枚棋子，再点空交点移子');
}

const scenes=[
 ['春庭','花下春庭',[-4.35,-2.12,1.92],[1.12,7.55,2.24],5700,'正庭 · 立石与花木'],
 ['秋千','烟柳秋千',[27.86,-12.68,1.64],[28,-8.5,2.48],8980,'卷首 · 柳间朱架与双旗'],
 ['御沟','曲栏临水',[22.54,-8.39,1.81],[12,-6.35,1.87],7540,'朱门 · 水岸松石与石栏'],
 ['妆阁','临镜簪花',[20.59,6.51,2.12],[21.45,9.03,1.56],6610,'临水阁 · 临镜梳妆'],
 ['乐轩','平轩弦歌',[-1.87,-9.81,2.149],[-.091,-7.54,1.35],4380,'平轩 · 琴席、青柱与石盆'],
 ['弈棋','一枰春色',[-3.17,6.78,2.203],[-1.22,8.66,1.241],3070,'正屋 · 棋盘与棋笥'],
 ['织绣','金缕绣架',[-4.06,7.81,2.13],[-5.42,9.66,1.42],2710,'正屋后侧 · 织绣'],
 ['写照','丹青未干',[-23.59,5.71,2.09],[-21.63,7.96,1.42],1810,'卷末 · 竹帘、画案与屏风'],
 ['全景','宫苑全览',[14,-35.8,30],[0,.35,1],4930,'全卷 · 自右向左展读']
];
let yaw=0,pitch=0,keys={},joy={x:0,y:0},foot=0,eye=1.68,active=-1,ray=new T.Raycaster(),mouse=new T.Vector2(),hidden=false;
function fly(b){routeStop();flying=b;$('#mode').textContent=b?'飞行':'步行';$('#fly').classList.toggle('on',b)}
function jump(i,detail=0){
 clearStone();
 drop();if(workshop)workshopToggle();active=i;const [k,n,p,q]=scenes[i];compareView(i);fly(i===8);camera.position.copy(vec(...p));camera.fov=innerWidth/innerHeight<.93?77:i===1?75:61;camera.updateProjectionMatrix();camera.rotation.order='YXZ';camera.lookAt(vec(...q));yaw=camera.rotation.y;pitch=camera.rotation.x;camera.updateMatrixWorld();
 eye=p[2]-height(p[0],-p[1]);foot=height(p[0],-p[1]);if(flying)eye=1.68;switchLens(i,detail);
 $('#play').hidden=!activities[i];$('#play').textContent=activities[i]?.[0]||'';
 
 document.querySelectorAll('nav button').forEach((b,j)=>b.classList.toggle('active',j===i));
 $('#number').textContent='0'+(i+1)+'   /   09';$('#place').textContent=n;
}
function height(x,z){
 let h=-5;
 for(const [a,b,c,w,d] of D.floors)if(Math.abs(x-a)<=w*.5+.001&&Math.abs(-z-b)<=d*.5+.001)h=Math.max(h,c);return h
}
function inBox(x,z,c,size,r=.225){
 return Math.abs(x-c.x)<size.x/2+r&&Math.abs(z-c.z)<size.z/2+r}
function valid(x,z){return routeValid(x,z)}
function step(dt){
 const s=(keys.ShiftLeft||keys.ShiftRight?5.6:2.58)*(flying?2:1)*dt;
 let a=(keys.KeyW||keys.ArrowUp?1:0)-(keys.KeyS||keys.ArrowDown?1:0)-joy.y,b=(keys.KeyD||keys.ArrowRight?1:0)-(keys.KeyA||keys.ArrowLeft?1:0)+joy.x;
 let pos=camera.position;
 if(flying){
 camera.translateZ(-a*s);camera.translateX(b*s);pos.y=clamp(pos.y+((keys.KeyE?1:0)-(keys.KeyQ?1:0))*s,.34,45);
 pos.x=clamp(pos.x,-52,52);pos.z=clamp(pos.z,-50,50)
 }else{
 routeMove(dt,!!(a||b));
 let vx=(-Math.sin(yaw)*a+Math.cos(yaw)*b)*s,vz=(-Math.cos(yaw)*a-Math.sin(yaw)*b)*s;
 if(a||b){if(routeStep(pos.x,pos.z,pos.x+vx,pos.z))pos.x+=vx;if(routeStep(pos.x,pos.z,pos.x,pos.z+vz))pos.z+=vz;eye+=(1.68-eye)*(1-Math.exp(-dt*2))}
 foot=height(pos.x,pos.z);pos.y+=(foot+eye-pos.y)*(1-Math.exp(-dt*14))
 }
}
function toggleFly(){
 if(workshop)workshopToggle();
 let p=camera.position;
 if(!flying){fly(true);toast('飞行 · 朝视线前进，Q 降 E 升');return}
 if(!valid(p.x,p.z)){jump(0);toast('已返回春庭');return}
 fly(false);eye=1.68;toast('步行')
}
function point(e){mouse.set(2*e.clientX/innerWidth-1,1-2*e.clientY/innerHeight);ray.setFromCamera(mouse,camera)}
function pick(e){
 point(e);ray.far=workshop?130:flying?24:5.5;
 if(workshop)return ray.intersectObjects(surfaces,false)[0];
 let hit=ray.intersectObjects(pickables,false)[0];if(!hit)return;
 ray.far=hit.distance+.005;
 let top=ray.intersectObjects(surfaces,false)[0];if(top&&top.distance<hit.distance-.025&&!top.object.parent.userData.obj)return;
 return hit
}
function drop(){
 if(drag){drag.body.angularDamping=.47;drag.body.wakeUp();drag=null;dirty=1}
}
function wake(o){
 for(const a of moves){
  if(isStone(a)&&!o.name.startsWith('BoardAndGame')&&!o.name.startsWith('LongDesk'))continue;
  const dx=Math.abs(a.group.position.x-o.group.position.x),dz=Math.abs(a.group.position.z-o.group.position.z);
  if(dx<.076+(a.size.x+o.size.x)*.5&&dz<.076+(a.size.z+o.size.z)*.5&&a.group.position.y>=o.group.position.y-.02)a.body.wakeUp()
 }
}
function reset(){clearStone();routeStop();
 drop();restore();
 for(const o of moves){
 let b=o.body;b.position.copy(o.home);b.quaternion.set(0,0,0,1);b.velocity.setZero();b.angularVelocity.setZero();b.aabbNeedsUpdate=true;b.sleep();o.group.position.copy(o.home);o.group.quaternion.identity()}
 for(const o of gates.concat([swing])){o.angle=o.target=o.home;o.vel=0;pose(o)}
 dirty=2;toast('器物与门扇已归位')
}
let activity,activityCache=new Map(),prevShot;
const activities={
 1:['荡秋千',installRide], 3:['对镜梳妆',installVanity],4:['抚琴',installMusic],
 5:['摆棋',null],6:['刺绣',installStitch],7:['研墨作画',installPaint],9:['临帖习字',installAlbum]
};
function leaveActivity(){
 if(!activity)return;
 try{activity.leave()}finally{
  activity=null;$('#activity').replaceChildren();document.body.classList.remove('creating');
  $('#experience').hidden=true;$('#toast').style.opacity=0;render.domElement.style.cursor='grab';
  camera.position.copy(prevShot.pos);camera.quaternion.copy(prevShot.q);camera.fov=prevShot.fov;
  camera.updateProjectionMatrix();camera.updateMatrixWorld();yaw=camera.rotation.y;pitch=camera.rotation.x;
  keys={};pan=null;dirty=2;motion=0;joy.x=joy.y=0;
 }
}
function play(i,item=null){
 if(!activities[i])return;
 leaveActivity();if($('#choices').open)$('#choices').close();
 if(workshop)workshopToggle();
 if(i===9)jump(3);else if(active!==i||flying)jump(i);
 if(i===5){jump(5,1);return}
 drop();pan=null;clearStone();routeStop();keys={};
 $('#reference').hidden=true;$('#compare').classList.remove('on');
 const [title,install]=activities[i];
 const root=$('#activity');
 if(!activityCache.has(i))activityCache.set(i,install({T,scene,camera,render,moves,toast,root,leave:leaveActivity,swing,pose}));
 prevShot={pos:camera.position.clone(),q:camera.quaternion.clone(),fov:camera.fov};
 document.body.classList.add('creating');$('#experience').hidden=false;$('#actname').textContent=title;
 activity=activityCache.get(i);
 try{activity.enter(item);camera.updateMatrixWorld();dirty=1}catch(e){console.error(e);leaveActivity();toast('器物暂时无法使用，请复原后重试')}
}
function setupActions(){
 // Make the persisted thread geometry visible even when walking past the silk frame.
 const sewing=installStitch({T,scene,camera,render,moves,toast,root:$('#activity'),leave:leaveActivity,swing,pose});
 sewing.prepare();activityCache.set(6,sewing);
 for(const id of [7,9]){
  let saved=false;
  try{saved=!!localStorage.getItem('spring-drawing-v1-'+(id===9?'album':'easel'))}catch{}
  if(saved){
   const draft=activities[id][1]({T,scene,camera,render,moves,toast,root:$('#activity')});
   draft.recover();activityCache.set(id,draft);
  }
 }
 $('#done').onclick=leaveActivity;
 for(let i of [3,7,6,4,1,5,9]){
  const b=document.createElement('button');b.textContent=activities[i][0];b.onclick=()=>play(i);$('#choicelist').append(b)
 }
 $('#ways').onclick=()=>$('#choices').showModal();
 $('#play').onclick=()=>play(active);
 const id=Number(new URLSearchParams(location.search).get('play'));
 if(activities[id])play(id)
}
function controls(){
 const can=render.domElement;
 const use={Silk_frame:6,Handscroll:7,Brush:7,Pigments:7,InkStone:7,Guqin:4,Pipa:4,BronzeMirror:3,RougeBox:3,Comb:3,DressingCasket:3,OpenAlbum:9};
 function grab(o,hit){
  if(!o.free)wake(o);
  drag={body:o.body,distance:hit.distance,offset:o.group.position.clone().sub(hit.point),o};
  o.body.angularDamping=.93;toast('松手放下'+(touch?'':' · 滚轮调节距离'))
 }
 scenes.forEach(([s],i)=>{let b=document.createElement('button');b.textContent=s;b.onclick=()=>jump(i);$('nav').append(b)});
 $('#inspect').onclick=()=>jump(active,(focal+1)%3);$('#workshop').onclick=workshopToggle;$('#fly').onclick=toggleFly;$('#reset').onclick=reset;$('#help').onclick=()=>$('dialog').showModal();$('#fs').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen?.();
 $('#tip').textContent=touch?'点地行走 · 滑动环视 · 轻点使用 · 拖动搬物':'点击地面行走　·　拖动环视　·　轻点器物使用　·　拖动搬起';
 setTimeout(()=>$('#tip').style.opacity=0,8400);
 window.onkeydown=e=>{
 if(activity){if(e.code==='Escape'){e.preventDefault();leaveActivity()}return}
 if(document.querySelector('dialog[open]'))return;
 
 if($('dialog').open||e.ctrlKey||e.metaKey||e.altKey)return;keys[e.code]=true;
 if(e.repeat)return;
 if(e.code==='Escape')clearStone();if(e.code==='KeyV'&&lenses[active])jump(active,(focal+1)%3);if(e.code==='KeyB')workshopToggle();if(e.code==='KeyF')toggleFly();if(e.code==='KeyR')reset();
 if(e.code==='KeyH'){hidden=!hidden;for(let n of document.querySelectorAll('header,footer,nav,#shade,#tip,#stick,#reference'))n.style.visibility=hidden?'hidden':'visible'}
 if(+e.key>=1&&+e.key<=9)jump(+e.key-1)
 };
 window.onkeyup=e=>keys[e.code]=false;window.onblur=()=>{keys={};pan=null;drop();joy.x=joy.y=0};
 can.onpointerdown=e=>{if(activity)return;
 if(e.button!==0)return;
 if(pan)return;can.setPointerCapture(e.pointerId);
 const hit=pick(e),o=workshop&&hit?freeGroup(hit.object.parent):hit?.object.parent.userData.obj;
 if(o)routeStop();
 pan={id:e.pointerId,x:e.clientX,y:e.clientY,o,dist:0};
 if(!workshop&&(isStone(o)||(chosenStone&&o?.name?.startsWith('BoardAndGame')))){pan.stoneHit=hit;return}
 clearStone();
 if(o?.body&&!o.sign){
 const task=!workshop&&use[o.name.split('.')[0]];
 if(task){pan.task=task;pan.pending=hit}
 else grab(o,hit)
 }
 };
 let lastHover=0;
 can.onpointermove=e=>{if(activity)return;
 if(!pan){
 if(!touch&&e.timeStamp-lastHover>185){lastHover=e.timeStamp;let hit=pick(e);can.style.cursor=hit?'pointer':'grab'}
 return}
 if(pan.id!==e.pointerId)return;
 let dx=e.clientX-pan.x,dy=e.clientY-pan.y;pan.dist+=Math.hypot(dx,dy);pan.x=e.clientX;pan.y=e.clientY;
 if(pan.pending){
  if(pan.dist<8)return;
  grab(pan.o,pan.pending);pan.pending=null
 }
 if(drag){point(e);return}
 yaw-=dx*.004;pitch=clamp(pitch-dy*.004,-1.51,1.51);camera.rotation.set(pitch,yaw,0,'YXZ')
 };
 can.onwheel=e=>{if(activity)return;if(drag)drag.distance=clamp(drag.distance-e.deltaY*(workshop?.022:.003),.55,workshop?110:6);else{camera.fov=clamp(camera.fov+e.deltaY*.024,32,83);camera.updateProjectionMatrix()}};
 can.onpointercancel=()=>{pan=null;drop()};
 can.onpointerup=e=>{if(activity)return;
 if(!pan||e.pointerId!==pan.id)return;
 let o=pan.o;if(pan.stoneHit&&pan.dist<8){handleStone(pan.stoneHit);pan=null;return}
 if(pan.pending&&pan.dist<8){
  const id=pan.task;pan=null;play(id,o.name);return
 }
 if(!o&&pan.dist<8&&!flying&&!workshop&&e.button===0)routeTap(e);
 if(o&&pan.dist<8){
 if(o.sign){o.target=o.target>.3?0:1.39;dirty=1}
 if(o===swing)o.vel+=o.vel>0?.81:-.81
 }
 pan=null;drop()
 };
 let stick=$('#stick');
 function move(e){let r=stick.getBoundingClientRect(),x=(e.clientX-r.x-53)/35,y=(e.clientY-r.y-53)/35,k=Math.max(1,Math.hypot(x,y));joy={x:x/k,y:y/k};$('#stick b').style.transform='translate('+joy.x*31+'px,'+joy.y*31+'px)'}
 stick.onpointerdown=e=>{stick.setPointerCapture(e.pointerId);move(e)};
 stick.onpointermove=e=>{if(stick.hasPointerCapture(e.pointerId))move(e)};
 stick.onlostpointercapture=()=>{joy={x:0,y:0};$('#stick b').style.transform=''}
}
function physics(dt){
 if(drag){
 ray.setFromCamera(mouse,camera);let b=drag.body;b.wakeUp();
 let v=ray.ray.at(drag.distance,new V()).add(drag.offset);v.y+=drag.o.free?.34:.115;
 let dv=cv(v).vsub(b.position).scale(11);const cap=drag.o.free?13:4;if(dv.length()>cap)dv.scale(cap/dv.length(),dv);b.velocity.copy(dv);
 }
 for(const o of gates){
 if(Math.abs(o.target-o.angle)+Math.abs(o.vel)<.0005)continue;
 o.vel+=((o.target-o.angle)*36-o.vel*10)*Math.min(.06,dt);o.angle+=o.vel*Math.min(.06,dt);pose(o);dirty=1
 }
 if(swing){let o=swing;o.vel+=(-2.9*Math.sin(o.angle)-.28*o.vel)*dt;o.angle+=o.vel*dt;if(Math.abs(o.angle)>.92){o.angle=Math.sign(o.angle)*.92;o.vel*=-.35}pose(o);if(Math.abs(o.vel)>.05)dirty=1}
 world.step(1/90,dt,7);
 for(let o of moves){
 if(o.body.sleepState===2)continue;
 if(o.body.position.y< -3){o.body.position.copy(o.home);o.body.velocity.setZero()}
 o.group.position.copy(o.body.position);o.group.quaternion.copy(o.body.quaternion);dirty=1
 }
}
let last=0,shadow=0,slow=0,motion=0;
let restoreScale=0;
function loop(t){
 const dt=Math.min(.11,(t-last)/1000);last=t;clock.value=t/1000;if(activity){activity.update?.(dt,t/1000);if(active===1)dirty=1}else{step(dt);physics(dt)}windowLight();wind(t/1000);
 if(dirty&&t-shadow>115){shadow=t;render.shadowMap.needsUpdate=true;dirty=0}
 if(dt>.036) slow=Math.min(slow+1,18);else slow=Math.max(slow-1,0);
 let moving=!!(pan||drag||joy.x||joy.y||Object.keys(keys).some(k=>keys[k])||(typeof routeState==='function'&&routeState()?.goal));
 if(moving&&slow>6&&render.getPixelRatio()>.78){restoreScale=render.getPixelRatio();render.setPixelRatio(.76)}
 if(moving)motion=t;
 if(restoreScale&&t-motion>500){render.setPixelRatio(restoreScale);restoreScale=0}
 film();requestAnimationFrame(loop)
}
// Screen-space contact shading in view-space metres. No painted shadow cards.
let target,composite,quadCam;
function setupFilm(){
 if(touch||lite||!render.extensions.has('EXT_color_buffer_float'))return;
 target=new T.WebGLRenderTarget(2,2,{type:T.HalfFloatType,samples:Math.min(2,render.capabilities.maxSamples),depthTexture:new T.DepthTexture(2,2,T.UnsignedIntType)});
 quadCam=new T.OrthographicCamera(-1,1,1,-1,0,2);
 composite=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
 uniforms:{focus:{value:0},beauty:{value:target.texture},depthMap:{value:target.depthTexture},inv:{value:camera.projectionMatrixInverse},screen:{value:new T.Vector2()},proj:{value:camera.projectionMatrix}},
 vertexShader:`varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`,
 fragmentShader:`varying vec2 vUv;
 uniform sampler2D beauty,depthMap;uniform mat4 inv,proj;uniform vec2 screen;uniform float focus;
 vec3 viewCoord(vec2 uv){vec4 v=inv*vec4(uv*2.-1.,texture2D(depthMap,uv).x*2.-1.,1.);return v.xyz/v.w;}
 void main(){
 vec3 p=viewCoord(vUv);vec3 n=normalize(cross(dFdx(p),dFdy(p)));
 vec3 color=texture2D(beauty,vUv).rgb;
 float ao=0.;
 if(p.z>-38.){
 vec2 scale=vec2(proj[0][0],proj[1][1])*.26/max(1.2,-p.z);
 float theta=6.283*fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 vec2 v=vec2(cos(theta),sin(theta));
 for(int i=0;i<16;i++){
 float k=(float(i)+.5)/16.;
 vec3 diff=viewCoord(clamp(vUv+v*scale*(.025+k*k),vec2(0.),vec2(1.)))-p;
 float dist=length(diff);
 ao+=max(0.,dot(n,diff)/(.0005+dist)-.085)*(1.-smoothstep(.035,.61,dist));
 v=mat2(-.73737,.67549,-.67549,-.73737)*v;
 }
 color*=1.-min(.68,ao*.245)*(1.-smoothstep(22.,38.,-p.z));}
 if(focus>0.01){
 // Sample the far field only. Keep in-focus edges and foreground objects clear.
 float fd=clamp(-viewCoord(vec2(.5)).z,focus*.77,focus*2.4);
 float coc=clamp((1.0-fd/max(.1,-p.z)-.11)*13./fd,0.,7.);
 if(coc>.42){
 vec3 accum=color;float nSamples=1.;vec2 dir=vec2(1.,0.);
 for(int i=1;i<=14;i++){
 vec2 loc=clamp(vUv+dir*sqrt(float(i)/14.)*coc*(screen.y/850.)/screen,vec2(0.),vec2(1.));
 float ok=smoothstep(.95*fd,1.18*fd,-viewCoord(loc).z);
 accum+=texture2D(beauty,loc).rgb*ok;nSamples+=ok;
 dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
 }
 color=accum/nSamples;}}
 color=mix(vec3(dot(color,vec3(.2126,.7152,.0722))),color,.922);
 color*=vec3(1.035,1.012,.987);
 gl_FragColor=vec4(color,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}));
}
function film(){
 if(!target||restoreScale){render.render(scene,camera);return}
 composite.material.uniforms.focus.value=activity?(activity===activityCache.get(3)?.68:activity===activityCache.get(7)?1.14:0):!lenses[active]||flying||focal===2?0:(focal===1?1.52:3.15);
 let s=render.getDrawingBufferSize(composite.material.uniforms.screen.value);
 target.setSize(s.x,s.y);render.setRenderTarget(target);render.render(scene,camera);render.setRenderTarget(null);render.render(composite,quadCam)
}
function incense(){
 let j=moves.find(x=>x.name.startsWith('IncenseBurner'));if(!j)return;
 let g=new T.BufferGeometry(),v=new Float32Array(128*3);
 for(let i=0;i<128;i++)v[i*3+1]=i/128;
 g.setAttribute('position',new T.BufferAttribute(v,3));
 const smoke=new T.Points(g,new T.ShaderMaterial({depthWrite:false,transparent:true,uniforms:{t:clock},vertexShader:`
 uniform float t;varying float h;
 void main(){
 h=fract(position.y+t*.16);float f=h*11.-t*1.48;
 vec3 p=vec3(.045*sin(f)*h+.12*h*h,.208+h*.93,.059*sin(h*12.-t)*h);
 vec4 q=modelViewMatrix*vec4(p,1.);
 gl_PointSize=clamp((13.+h*92.)/-q.z,1.,110.);gl_Position=projectionMatrix*q;}`,
 fragmentShader:`varying float h;void main(){float a=1.-smoothstep(.05,.5,length(gl_PointCoord-.5));gl_FragColor=vec4(.83,.82,.755,a*.04*(1.-h));}`}));
 j.group.add(smoke)
}

function compareView(i){
 let s=scenes[i], art=$('#original');art.style.objectPosition=clamp((s[4]-478)/88.58,0,100)+'% 50%';
 $('#caption').textContent=s[5];$('#original').alt='仇英《汉宫春晓》局部 · '+s[5];
}
$('#compare').onclick=()=>{$('#reference').hidden=!$('#reference').hidden;$('#compare').classList.toggle('on',!$('#reference').hidden);compareView(Math.max(active,0))};
$('#closeRef').onclick=()=>$('#compare').click();
$('#original').onclick=()=>{let d=$('#scrollView');d.showModal();const s=scenes[Math.max(0,active)];$('#long').scrollLeft=s[4]/9814*$('#long').scrollWidth-$('#long').clientWidth/2};
function fallback(e){
 console.error(e);
 $('#wait').hidden=true;$('#wait').style.display='none';document.body.classList.add('gallery');
 const can=document.querySelector('canvas');if(can)can.remove();
 document.querySelector('nav').replaceChildren();
 function select(i){
 active=i;$('#still').src='views/'+i+'.jpg';compareView(i);$('#number').textContent='0'+(i+1)+' / 09';$('#place').textContent=scenes[i][1];
 document.querySelectorAll('nav button').forEach((b,j)=>b.classList.toggle('active',j===i))
 }
 scenes.forEach(([s],i)=>{let b=document.createElement('button');b.textContent=s;b.onclick=()=>select(i);$('nav').append(b)});
 $('#help').onclick=()=>$('dialog').showModal();
 const noGL=e?.message==='NO_WEBGL2';
 $('#tip').textContent=noGL?'静态预览，无法行走。请在启用图形加速的 Chrome 或 Safari 中打开。':'三维模型未载入，当前为静态预览。';
 const retry=document.createElement('button');retry.textContent='重试三维漫游';
 retry.onclick=()=>{let u=new URL(location.href);u.searchParams.set('lite','1');u.searchParams.set('retry',Date.now());u.hash=String(active);location.replace(u)};
 $('#tip').append('　',retry);select(clamp(parseInt(location.hash.slice(1),10)||0,0,8));
}

// Plan on a 16 cm grid, then use exact target coordinates. The search
// reserves an additional 3.6 cm of body clearance around obstacles. This
// covers half a sample when the animation frames subdivide a segment.
const walk={path:[],goal:null,mark:null,ttl:0,retry:0};
let walkStatic=null;
function walkIndex(){
 if(walkStatic)return walkStatic;
 const bins=new Map();
 function insert(x,z,w,d,low,high,pad=.221){
  const X=w*.5+pad,Z=d*.5+pad,box={x,z,X,Z,low,high};
  for(let a=Math.floor(x-X);a<=x+X;a++)for(let b=Math.floor(z-Z);b<=z+Z;b++){
   const k=a+256*b;if(!bins.has(k))bins.set(k,[]);bins.get(k).push(box);
  }
 }
 for(const [x,y,z,w,d,h,solid] of D.colliders)if(solid)insert(x,-y,w,d,z-h/2,z+h/2);
 for(const [name,p,s] of D.objects)if(name.startsWith('Raised_bed'))insert(p[0],-p[1],s[0],s[1],-.2,.66,.045);
 return walkStatic=bins;
}
function walkBodies(){
 const list=[];
 for(const o of [...gates,...moves]){
  const {x,y,z,w}=o.group.quaternion,p=o.group.position,s=o.size;
  const ax=1-2*(y*y+z*z),az=2*(x*z-y*w),ay=2*(x*y+z*w);
  const bx=2*(x*y-z*w),bz=2*(y*z+x*w),by=1-2*(x*x+z*z);
  const cx=2*(x*z+y*w),cz=1-2*(x*x+y*y),cy=2*(y*z-x*w);
  const r=Math.hypot(ax,az),u=r>.01?ax/r:1,v=r>.01?az/r:0;
  const X=(Math.abs(u*ax+v*az)*s.x+Math.abs(u*bx+v*bz)*s.y+Math.abs(u*cx+v*cz)*s.z)/2+.202;
  const Z=(Math.abs(u*az-v*ax)*s.x+Math.abs(u*bz-v*bx)*s.y+Math.abs(u*cz-v*cx)*s.z)/2+.202;
  const H=(Math.abs(ay)*s.x+Math.abs(by)*s.y+Math.abs(cy)*s.z)/2;
  list.push({x:p.x,z:p.z,u,v,X,Z,low:p.y-H,high:p.y+H});
 }
 if(swing)list.push({x:swing.anchor.x,z:swing.anchor.z,u:1,v:0,X:swing.size.x/2+.22,Z:.52,low:0,high:2});
 return list;
}
function walkSurface(x,z,bodies,clearance=0){
 if(Math.abs(x)>30.6||Math.abs(z)>17.58)return -9;
 const h=height(x,z);if(h<-.3)return -9;
 const near=walkIndex().get(Math.floor(x)+256*Math.floor(z));
 if(near)for(const a of near)if(a.high>h+.25&&a.low<h+1.68&&Math.abs(x-a.x)<a.X+clearance&&Math.abs(z-a.z)<a.Z+clearance)return -9;
 for(const a of bodies){
  if(a.high<h+.18||a.low>h+1.68)continue;
  const dx=x-a.x,dz=z-a.z;
  if(Math.abs(dx*a.u+dz*a.v)<a.X+clearance&&Math.abs(dz*a.u-dx*a.v)<a.Z+clearance)return -9;
 }
 return h;
}
function routeValid(x,z){return walkSurface(x,z,walkBodies())>-.3}
function routeStep(x,z,X,Z,bodies=walkBodies(),clearance=0){
 let h=height(x,z);const n=Math.max(1,Math.ceil(Math.hypot(X-x,Z-z)/.068));
 for(let i=1;i<=n;i++){
  const a=walkSurface(x+(X-x)*i/n,z+(Z-z)*i/n,bodies,clearance);
  if(a<-.3||Math.abs(a-h)>.21)return false;h=a;
 }
 return true;
}
function walkPlan(start,goal,bodies){
 const clear=(a,b)=>routeStep(a.x,a.z,b.x,b.z,bodies);
 if(clear(start,goal))return [goal];
 const pitch=.16,W=401,count=W*235;
 const cx=id=>(id%W-200)*pitch,cz=id=>(Math.floor(id/W)-117)*pitch;
 const key=(x,z)=>Math.round(x/pitch)+200+(Math.round(z/pitch)+117)*W;
 const alt=new Float32Array(count);alt.fill(-99);
 const h=i=>alt[i]===-99?(alt[i]=walkSurface(cx(i),cz(i),bodies)):alt[i];
 const parent=new Int32Array(count),cost=new Float64Array(count),done=new Uint8Array(count);
 cost.fill(Infinity);
 const heap=[],distance=i=>Math.hypot(goal.x-cx(i),goal.z-cz(i));
 function enqueue(id,g,from){
  if(g>=cost[id])return;
  cost[id]=g;parent[id]=from;
  const item={id,f:g+distance(id)};
  let n=heap.length;
  while(n>0){
   const p=(n-1)>>1;
   if(heap[p].f<=item.f)break;
   heap[n]=heap[p];n=p;
  }
  heap[n]=item;
 }
 function pop(){
  const id=heap[0].id,tail=heap.pop();
  if(!heap.length)return id;
  let n=0;
  while(n*2+1<heap.length){
   let c=n*2+1;
   if(c+1<heap.length&&heap[c+1].f<heap[c].f)c++;
   if(tail.f<=heap[c].f)break;
   heap[n]=heap[c];n=c;
  }
  heap[n]=tail;return id;
 }
 const seed=key(start.x,start.z);
 for(let dz=-1;dz<=1;dz++)for(let dx=-1;dx<=1;dx++){
  const i=seed+dx+dz*W;
  if(h(i)>-.3&&clear(start,{x:cx(i),z:cz(i)}))
   enqueue(i,Math.hypot(cx(i)-start.x,cz(i)-start.z),-1);
 }
 const dirs=[1,-1,W,-W,W+1,W-1,-W+1,-W-1];
 while(heap.length){
  let id=pop();if(done[id])continue;
  done[id]=1;
  if(distance(id)<.29&&clear({x:cx(id),z:cz(id)},goal)){
   const p=[goal];
   while(id!==-1){p.push({x:cx(id),z:cz(id)});id=parent[id]}
   p.push(start);p.reverse();
   const result=[];
   for(let a=0;a<p.length-1;){
    let b=a+1;
    if(!clear(p[a],p[b]))return null;
    while(b+1<p.length&&clear(p[a],p[b+1]))b++;
    result.push(p[b]);a=b;
   }
   return result;
  }
  const from=h(id);
  for(const k of dirs){
   const j=id+k;
   if(done[j]||h(j)<-.3||Math.abs(from-h(j))>.21)continue;
   const diagonal=Math.abs(k)!==1&&Math.abs(k)!==W;
   if(diagonal){
    const side=k>0?W:-W;
    if(Math.abs(h(id+side)-from)>.21||Math.abs(h(j-side)-from)>.21)continue;
   }
   const g=cost[id]+pitch*(diagonal?Math.SQRT2:1);
   if(g>=cost[j])continue;
   if(!routeStep(cx(id),cz(id),cx(j),cz(j),bodies))continue;
   enqueue(j,g,id);
  }
 }
 return null;
}
function routeStop(){
 walk.goal=null;walk.path=[];walk.ttl=0;walk.retry=0;
 if(walk.mark)walk.mark.visible=false;
}
function routeState(){return {goal:walk.goal,target:walk.goal,remaining:walk.path.length}}
function routeTo(x,z){
 routeStop();
 if(flying||workshop||!Number.isFinite(x+z))return false;
 const bodies=walkBodies(),h=walkSurface(x,z,bodies);
 if(h<-.3){toast(height(x,z)<-.3?'此处没有步道，请点岸边或桥面':'落点被挡，请点旁边的空地');return false}
 const goal={x,z},p=walkPlan(camera.position,goal,bodies);
 if(!p){toast('暂时走不到那里，请打开门扇或另选落点');return false}
 if(!walk.mark){
  const mark=new T.Group();
  for(const [inner,outer,color] of [[.136,.164,0xffe8ac],[.174,.184,0x4d3220],[.001,.028,0xffefd0]]){
   const ring=new T.Mesh(new T.RingGeometry(inner,outer,48),new T.MeshBasicMaterial({color,transparent:true,depthWrite:false,toneMapped:false}));
   ring.rotation.x=-Math.PI/2;mark.add(ring);
  }
  scene.add(mark);walk.mark=mark;
 }
 walk.mark.position.set(x,h+.035,z);walk.mark.visible=true;
 walk.path=p;walk.goal=goal;return true;
}
function routeTap(e){
 routeStop();
 point(e);ray.far=78;
 const hit=ray.intersectObjects(surfaces,false)[0],p=hit?.point;
 if(!p||Math.abs(p.y-height(p.x,p.z))>.115||height(p.x,p.z)<-.3){
  toast('请点院中地面、台阶或廊桥');return false;
 }
 return routeTo(p.x,p.z);
}
function routeMove(dt,manual){
 if(!walk.goal&&!walk.ttl)return;
 if(manual||flying||workshop||drag){routeStop();return}
 if(walk.ttl){
  walk.ttl=Math.max(0,walk.ttl-dt);
  for(const ring of walk.mark.children)ring.material.opacity=walk.ttl/.36;
  if(!walk.ttl)routeStop();
  return;
 }
 walk.mark.scale.setScalar(1+.08*Math.cos(clock.value*5));
 for(const ring of walk.mark.children)ring.material.opacity=.93;
 const p=camera.position,bodies=walkBodies();
 let budget=(keys.ShiftLeft||keys.ShiftRight?5.4:2.8)*dt;
 while(walk.path.length&&budget>0){
  const next=walk.path[0],dx=next.x-p.x,dz=next.z-p.z,length=Math.hypot(dx,dz);
  const amount=length<=budget?1:budget/length;
  const x=p.x+dx*amount,z=p.z+dz*amount;
  if(!routeStep(p.x,p.z,x,z,bodies,-.036)){
   if(++walk.retry<=4){
    const alt=walkPlan(p,walk.goal,bodies);
    if(alt){walk.path=alt;return}
   }
   routeStop();toast('路被挡住了，请重新选择落点');return;
  }
  p.x=x;p.z=z;budget-=length;
  if(amount===1)walk.path.shift();
 }
 eye+=(1.68-eye)*(1-Math.exp(-dt*2));
 if(!walk.path.length){walk.goal=null;walk.ttl=.36}
}


start().catch(fallback);


