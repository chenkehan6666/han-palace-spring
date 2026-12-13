import * as T from 'three';
import * as C from 'cannon-es';
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js';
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
 render.setPixelRatio(Math.min(devicePixelRatio,touch?1.25:1.6,Math.sqrt(2750000/(innerWidth*innerHeight))));
}
async function start(){
 render=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});document.body.prepend(render.domElement);resize();window.addEventListener('resize',resize);
 render.shadowMap.enabled=true;render.shadowMap.type=T.PCFSoftShadowMap;render.shadowMap.autoUpdate=false;
 render.toneMapping=T.ACESFilmicToneMapping;render.toneMappingExposure=1.02;
 scene.fog=new T.FogExp2(0xc7d4d3,.012);
 sun=new T.DirectionalLight(0xffdfb7,3.28);sun.position.copy(vec(32,-24,22));sun.castShadow=true;
 sun.shadow.mapSize.setScalar(touch?2048:4096);Object.assign(sun.shadow.camera,{left:-36,right:36,bottom:-29,top:29,near:.5,far:110});sun.shadow.camera.updateProjectionMatrix();
 sun.shadow.normalBias=.021;sun.shadow.bias=-.00012;
 scene.add(sun,new T.HemisphereLight(0xfff5e5,0xffdfc3,.66));
 info(9,'铺陈山水');
 D=await (await fetch('palace.json')).json();
 const tl=new T.TextureLoader();
 let raw=fetch('palace.bin.gz').then(async r=>{
 if(!r.ok)throw Error('场景文件未加载');let a=await r.arrayBuffer();
 return new Uint8Array(a)[0]===31?new Response(new Blob([a]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():a});
 const loadTex=async(i,n)=>{
 const t=await tl.loadAsync('maps/'+D.textures[i]+(n?'_nor_gl.jpg':'_Diffuse.jpg'));t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;if(!n)t.colorSpace=T.SRGBColorSpace;return t};
 for(const [a,b] of [[0,9],[20,8],[-20,8],[17,-10]]){
 let l=new T.PointLight(0xffcf95,6,6,1.85);l.position.copy(vec(a-1.8,b-.4,3.1));scene.add(l)}
 let maps=D.textures.map(async (s,i)=>i?Promise.all([loadTex(i,false),loadTex(i,true)]):[null,null]);
 const hdr=new HDRLoader().loadAsync('maps/kloofendal_48d_partly_cloudy_puresky.hdr');
 const [geom,env,tx]=await Promise.all([raw,hdr,Promise.all(maps)]);
 env.mapping=T.EquirectangularReflectionMapping;scene.background=scene.environment=env;
 scene.environmentIntensity=.53;scene.backgroundIntensity=.79;scene.backgroundBlurriness=.032;
 info(57,'安放梁柱与器物');await new Promise(r=>setTimeout(r,30));
 const palette=D.materials.map(([m,col,r,mt,t])=>{
 let c=new T.Color(col);if(m==='lamp')c.multiplyScalar(2.5);
 return [c.r,c.g,c.b,r,mt,m.startsWith('leaf')?1:m.startsWith('cloth')?2:0,t]});
 function mat(i){
 if(shaders[i])return shaders[i];
 const m=new T.MeshStandardMaterial({side:T.DoubleSide,vertexColors:true,map:tx[i][0],normalMap:tx[i][1],normalScale:new T.Vector2(.48,.48)});
 m.onBeforeCompile=s=>{
 s.uniforms.uTime=clock;
 s.vertexShader='attribute vec3 props; varying vec3 details;uniform float uTime;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
 details=props;
 if(props.z>.5){
 vec3 wp=(modelMatrix*vec4(position,1.)).xyz;
 float w=sin(wp.x*1.12+wp.z*.59+uTime*1.36)+.35*sin(wp.y*3.8+uTime*2.5+wp.z*1.36);
 if(props.z<1.5) transformed.xz+=vec2(.028,.018)*w*clamp(wp.y*.6,.08,1.);
 else transformed.z+=.038*w*clamp((3.5-wp.y)*.55,0.,1.);
 }`);
 s.fragmentShader=s.fragmentShader.replace("#include <fog_fragment>",`#include <fog_fragment>
 gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor,smoothstep(50.,110.,vFogDepth)*.89);`);
 s.fragmentShader='varying vec3 details;\n'+s.fragmentShader.replace('#include <map_fragment>',i?'diffuseColor.rgb *= .36 + texture2D(map,vMapUv).rgb * 1.95;':'').replace('#include <roughnessmap_fragment>','float roughnessFactor=details.x;').replace('#include <metalnessmap_fragment>','float metalnessFactor=details.y;');
 };return shaders[i]=m;
 }
 const u=new Uint16Array(geom),sn=new Int8Array(geom),by=new Uint8Array(geom),iv=new Int16Array(geom);
 let offset=0;
 for(const [name,mid,span,num,mass,piv,zone] of D.objects){
 const group=new T.Group();group.name=name;group.position.copy(vec(...mid));group.userData={zone};scene.add(group);
 let batches=new Map();
 for(let k=offset;k<offset+num;k++){
 const t=palette[u[k*8+7]][6];let b=batches.get(t);if(!b){b={n:0};batches.set(t,b)}b.n++}
 for(let b of batches.values()){b.a=new Float32Array(b.n*14);b.p=0}
 for(let k=offset;k<offset+num;k++){
 const j=k*8,h=k*16,c=palette[u[j+7]],b=batches.get(c[6]),a=b.a,p=b.p,occ=by[h+9]/255;
 a[p]=(u[j]/65535-.5)*span[0];a[p+1]=(u[j+2]/65535-.5)*span[2];a[p+2]=-(u[j+1]/65535-.5)*span[1];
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
 info(83,'点亮晨光');pond();air();incense();controls();setupFilm();jump(0);await new Promise(r=>setTimeout(r,28));
 render.shadowMap.needsUpdate=true;film();$('#wait').style.opacity=0;setTimeout(()=>$('#wait').remove(),620);
 window.palace={moves,gates,swing,camera,scene,render,world,jump,reset,water};requestAnimationFrame(loop);
}
function makeBody(pos,size,mass){
 let body=new C.Body({mass,position:cv(pos),shape:new C.Box(new C.Vec3(...size.toArray().map(v=>Math.max(.009,v*.496)))),linearDamping:.25,angularDamping:.47,allowSleep:true,sleepTimeLimit:.68,sleepSpeedLimit:.08});world.addBody(body);return body}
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
 water=new Water(new T.PlaneGeometry(23,14),{textureWidth:touch?384:896,textureHeight:touch?384:896,waterNormals:t,sunDirection:sun.position.clone().normalize(),sunColor:0xffeacd,waterColor:0x38695e,distortionScale:1.1,fog:true});
 water.rotation.x=-Math.PI/2;water.position.set(17.5,-.25,10);water.material.uniforms.size.value=3.3;water.material.fragmentShader=water.material.fragmentShader.replace('vec3( 0.1 ) + reflectionSample * 0.9','vec3(0.014,0.04,0.037) + reflectionSample * 0.78').replace('float rf0 = 0.3','float rf0 = 0.42');
 scene.add(water)
}
const petals=[],dummy=new T.Object3D();let petalMesh;
function air(){
 petalMesh=new T.InstancedMesh(new T.SphereGeometry(1,5,3),new T.MeshStandardMaterial({color:0xffcac1}),200);petalMesh.frustumCulled=false;
 for(let i=0;i<200;i++)petals.push([[-13,2],[4,5.3],[25,.9],[-22,9.5],[10.8,-14.8]][i%5].concat([Math.random()*6,Math.random()*6,Math.random()*5]));scene.add(petalMesh);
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
const scenes=[
 ['春庭','春庭初见',[-6.9,-8,2.26],[.7,6,2.32]],
 ['写照','丹青未干',[-4.15,6.72,2.24],[-1.47,9.15,1.55]],
 ['棋局','一枰春色',[17.3,6.15,2.43],[18.29,7.95,1.44]],
 ['琴榭','水榭听琴',[12.81,-12.68,2.12],[15.65,-9.65,1.46]],
 ['绣阁','绣阁余香',[-19.71,6.16,2.11],[-21.89,8.12,1.41]],
 ['秋千','柳外秋千',[-14.25,-10.6,1.72],[-17.8,-6,1.86]],
 ['御沟','柳岸浮光',[8.35,-12.68,1.3],[17.5,-8,.96]],
 ['全景','宫苑全览',[18,-32.4,26],[0,.33,1.2]]
];
let yaw=0,pitch=0,keys={},joy={x:0,y:0},foot=0,eye=1.68,active=-1,ray=new T.Raycaster(),mouse=new T.Vector2(),hidden=false;
function fly(b){flying=b;$('#mode').textContent=b?'飞行':'步行';$('#fly').classList.toggle('on',b)}
function jump(i){
 drop();if(workshop)workshopToggle();active=i;const [k,n,p,q]=scenes[i];fly(i>=6);camera.position.copy(vec(...p));camera.fov=innerWidth/innerHeight<.93?77:61;camera.updateProjectionMatrix();camera.rotation.order='YXZ';camera.lookAt(vec(...q));yaw=camera.rotation.y;pitch=camera.rotation.x;camera.updateMatrixWorld();
 eye=p[2]-height(p[0],-p[1]);foot=height(p[0],-p[1]);if(flying)eye=1.68;
 document.querySelectorAll('nav button').forEach((b,j)=>b.classList.toggle('active',j===i));
 $('#number').textContent='0'+(i+1)+'   /   08';$('#place').textContent=n;
}
function height(x,z){
 let h=-5;
 for(const [a,b,c,w,d] of D.floors)if(Math.abs(x-a)<=w*.5+.001&&Math.abs(-z-b)<=d*.5+.001)h=Math.max(h,c);return h
}
function inBox(x,z,c,size,r=.225){
 return Math.abs(x-c.x)<size.x/2+r&&Math.abs(z-c.z)<size.z/2+r}
function valid(x,z){
 const h=height(x,z);
 if(h<-.3||Math.abs(x)>30.6||Math.abs(z)>17.58)return false;
 for(const [a,b,c,w,d,k,walk] of D.colliders)
 if(walk&&c+k/2>h+.38&&c-k/2<h+1.55&&Math.abs(x-a)<w/2+.22&&Math.abs(z+b)<d/2+.22)return false;
 for(const o of gates.concat(moves)){
 const v=o.group.position;if(v.y+o.size.y*.5<h+.28||v.y-o.size.y*.5>h+1.66)continue;
 if(Math.abs(x-v.x)>o.size.length()+1||Math.abs(z-v.z)>o.size.length()+1)continue;
 let l=new V(x-v.x,0,z-v.z).applyQuaternion(o.group.quaternion.clone().invert());
 if(Math.abs(l.x)<o.size.x/2+.2&&Math.abs(l.z)<o.size.z/2+.2)return false
 }
 return true
}
function step(dt){
 const s=(keys.ShiftLeft||keys.ShiftRight?5.6:2.58)*(flying?2:1)*dt;
 let a=(keys.KeyW||keys.ArrowUp?1:0)-(keys.KeyS||keys.ArrowDown?1:0)-joy.y,b=(keys.KeyD||keys.ArrowRight?1:0)-(keys.KeyA||keys.ArrowLeft?1:0)+joy.x;
 let pos=camera.position;
 if(flying){
 camera.translateZ(-a*s);camera.translateX(b*s);pos.y=clamp(pos.y+((keys.KeyE?1:0)-(keys.KeyQ?1:0))*s,.34,45);
 pos.x=clamp(pos.x,-52,52);pos.z=clamp(pos.z,-50,50)
 }else{
 let vx=(-Math.sin(yaw)*a+Math.cos(yaw)*b)*s,vz=(-Math.cos(yaw)*a-Math.sin(yaw)*b)*s;
 if(a||b){if(valid(pos.x+vx,pos.z))pos.x+=vx;if(valid(pos.x,pos.z+vz))pos.z+=vz;eye+=(1.68-eye)*(1-Math.exp(-dt*2))}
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
 for(const a of moves)if(a.body.position.distanceTo(o.body.position)<o.size.length()+1.6)a.body.wakeUp();
}
function reset(){
 drop();restore();
 for(const o of moves){
 let b=o.body;b.position.copy(o.home);b.quaternion.set(0,0,0,1);b.velocity.setZero();b.angularVelocity.setZero();b.aabbNeedsUpdate=true;b.sleep();o.group.position.copy(o.home);o.group.quaternion.identity()}
 for(const o of gates.concat([swing])){o.angle=o.target=o.home;o.vel=0;pose(o)}
 dirty=2;toast('器物与门扇已归位')
}
function controls(){
 const can=render.domElement;
 scenes.forEach(([s],i)=>{let b=document.createElement('button');b.textContent=s;b.onclick=()=>jump(i);$('nav').append(b)});
 $('#workshop').onclick=workshopToggle;$('#fly').onclick=toggleFly;$('#reset').onclick=reset;$('#help').onclick=()=>$('dialog').showModal();$('#fs').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen?.();
 $('#tip').textContent=touch?'左侧移动 · 滑动环视 · 轻点门扇 · 拖动器物':'W A S D 行走　·　拖动环视　·　轻点门扇　·　拖动器物';
 setTimeout(()=>$('#tip').style.opacity=0,9400);
 window.onkeydown=e=>{
 if($('dialog').open||e.ctrlKey||e.metaKey||e.altKey)return;keys[e.code]=true;
 if(e.repeat)return;
 if(e.code==='KeyB')workshopToggle();if(e.code==='KeyF')toggleFly();if(e.code==='KeyR')reset();
 if(e.code==='KeyH'){hidden=!hidden;for(let n of document.querySelectorAll('header,footer,nav,#shade,#tip,#stick'))n.style.visibility=hidden?'hidden':'visible'}
 if(+e.key>=1&&+e.key<=8)jump(+e.key-1)
 };
 window.onkeyup=e=>keys[e.code]=false;window.onblur=()=>{keys={};pan=null;drop();joy.x=joy.y=0};
 can.onpointerdown=e=>{
 if(pan)return;can.setPointerCapture(e.pointerId);
 const hit=pick(e),o=workshop&&hit?freeGroup(hit.object.parent):hit?.object.parent.userData.obj;
 pan={id:e.pointerId,x:e.clientX,y:e.clientY,o,dist:0};
 if(o?.body&&!o.sign){
 wake(o);drag={body:o.body,distance:hit.distance,offset:o.group.position.clone().sub(hit.point),o};
 o.body.angularDamping=.93;toast('松手放下'+(touch?'':' · 滚轮调节距离'))
 }
 };
 let lastHover=0;
 can.onpointermove=e=>{
 if(!pan){
 if(!touch&&e.timeStamp-lastHover>110){lastHover=e.timeStamp;let hit=pick(e);can.style.cursor=hit?'pointer':'grab'}
 return}
 if(pan.id!==e.pointerId)return;
 let dx=e.clientX-pan.x,dy=e.clientY-pan.y;pan.dist+=Math.hypot(dx,dy);pan.x=e.clientX;pan.y=e.clientY;
 if(drag){point(e);return}
 yaw-=dx*.004;pitch=clamp(pitch-dy*.004,-1.51,1.51);camera.rotation.set(pitch,yaw,0,'YXZ')
 };
 can.onwheel=e=>{if(drag)drag.distance=clamp(drag.distance-e.deltaY*(workshop?.022:.003),.55,workshop?110:6);else{camera.fov=clamp(camera.fov+e.deltaY*.024,32,83);camera.updateProjectionMatrix()}};
 can.onpointercancel=()=>{pan=null;drop()};
 can.onpointerup=e=>{
 if(!pan||e.pointerId!==pan.id)return;
 let o=pan.o;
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
 o.vel+=((o.target-o.angle)*36-o.vel*10)*dt;o.angle+=o.vel*dt;pose(o);dirty=1
 }
 if(swing){let o=swing;o.vel+=(-2.9*Math.sin(o.angle)-.28*o.vel)*dt;o.angle+=o.vel*dt;if(Math.abs(o.angle)>.92){o.angle=Math.sign(o.angle)*.92;o.vel*=-.35}pose(o);if(Math.abs(o.vel)>.05)dirty=1}
 world.step(1/90,dt,7);
 for(let o of moves){
 if(o.body.sleepState===2)continue;
 if(o.body.position.y< -3){o.body.position.copy(o.home);o.body.velocity.setZero()}
 o.group.position.copy(o.body.position);o.group.quaternion.copy(o.body.quaternion);dirty=1
 }
}
let last=0,shadow=0;
function loop(t){
 const dt=Math.min(.06,(t-last)/1000);last=t;clock.value=t/1000;step(dt);physics(dt);wind(t/1000);
 if(dirty&&t-shadow>115){shadow=t;render.shadowMap.needsUpdate=true;dirty=0}
 film();requestAnimationFrame(loop)
}
// Screen-space contact shading in view-space metres. No painted shadow cards.
let target,composite,quadCam;
function setupFilm(){
 if(touch||!render.extensions.has('EXT_color_buffer_float'))return;
 target=new T.WebGLRenderTarget(2,2,{type:T.HalfFloatType,samples:Math.min(4,render.capabilities.maxSamples),depthTexture:new T.DepthTexture(2,2,T.UnsignedIntType)});
 quadCam=new T.OrthographicCamera(-1,1,1,-1,0,2);
 composite=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
 uniforms:{beauty:{value:target.texture},depthMap:{value:target.depthTexture},inv:{value:camera.projectionMatrixInverse},screen:{value:new T.Vector2()},proj:{value:camera.projectionMatrix}},
 vertexShader:`varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`,
 fragmentShader:`varying vec2 vUv;
 uniform sampler2D beauty,depthMap;uniform mat4 inv,proj;uniform vec2 screen;
 vec3 viewCoord(vec2 uv){vec4 v=inv*vec4(uv*2.-1.,texture2D(depthMap,uv).x*2.-1.,1.);return v.xyz/v.w;}
 void main(){
 vec3 p=viewCoord(vUv);vec3 n=normalize(cross(dFdx(p),dFdy(p)));
 vec3 color=texture2D(beauty,vUv).rgb;
 float ao=0.;
 if(p.z>-38.){
 vec2 scale=vec2(proj[0][0],proj[1][1])*.26/max(1.2,-p.z);
 float theta=6.283*fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 vec2 v=vec2(cos(theta),sin(theta));
 for(int i=0;i<24;i++){
 float k=(float(i)+.5)/24.;
 vec3 diff=viewCoord(clamp(vUv+v*scale*(.025+k*k),vec2(0.),vec2(1.)))-p;
 float dist=length(diff);
 ao+=max(0.,dot(n,diff)/(.0005+dist)-.085)*(1.-smoothstep(.035,.61,dist));
 v=mat2(-.73737,.67549,-.67549,-.73737)*v;
 }
 color*=1.-min(.59,ao*.122)*(1.-smoothstep(22.,38.,-p.z));}
 color*=vec3(1.035,1.012,.987);
 gl_FragColor=vec4(color,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}));
}
function film(){
 if(!target){render.render(scene,camera);return}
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
start().catch(e=>{console.error(e);info(100,'载入失败，请检查网络与 WebGL 2 支持后刷新')});

