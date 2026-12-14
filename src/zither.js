// The strings are registered to the instrument bodies in the shared Blender scene.
export function installMusic({T,camera,render,moves,root,toast}){
 const canvas=render.domElement;
 let audio,out,controller,current=0,live=false,record=false,started=0,events=[],queued=[],lastNote=-1,drag=false;
 const cache=new Map(),voices=new Set(),ray=new T.Raycaster(),plane=new T.Plane(),v=new T.Vector3();
 const setups=[
  {name:'Guqin',label:'古琴',tuning:[65.406,73.416,87.307,98,110,130.813,146.832],x:-1.016,z:7.915,y:1.417,len:1.22,a:.018,b:.023},
  {name:'Pipa',label:'琵琶',tuning:[110,146.832,164.814,220],x:-.742,z:7.596,y:1.443,len:.65,a:.017,b:.012}
 ];
 function sound(){
   if(!audio){
    const Context=window.AudioContext||window.webkitAudioContext;
    if(!Context){toast('此浏览器不能播放琴声');return}
    audio=new Context();out=audio.createGain();out.gain.value=.48;
    const body=audio.createBiquadFilter();body.type='peaking';body.frequency.value=480;body.Q.value=1.7;body.gain.value=3.8;
    const comp=audio.createDynamicsCompressor();
    out.connect(body);body.connect(comp);comp.connect(audio.destination);
    const echo=audio.createDelay(.26),send=audio.createGain();echo.delayTime.value=.098;send.gain.value=.147;
    body.connect(echo);echo.connect(send);send.connect(comp)
   }
   if(audio.state==='suspended')audio.resume();
 }
 function timbre(id,i){
  const key=id+'-'+i;if(cache.has(key))return cache.get(key);
  const rate=audio.sampleRate,f=setups[id].tuning[i],N=Math.round(rate*(id?1.94:3.33));
  const buffer=audio.createBuffer(1,N,rate),arr=buffer.getChannelData(0);
  const n=Math.floor(rate/f-.5),fract=rate/f-n-.5;
  const noise=new Float32Array(n);
  let prev=0;
  for(let j=0;j<n;j++){
   prev=.64*prev+.36*(Math.random()*2-1);
   noise[j]=prev*.74+.31*Math.sin(Math.PI*2*j/n)+.23*Math.sin(Math.PI*4*j/n)+.08*Math.sin(Math.PI*8*j/n)
  }
  let z=0;
  for(let k=0;k<N;k++){
   const j=k%n,t=k/rate;
   const a=noise[j],b=(noise[(j+1)%n]+a)*.5;
   noise[j]=(id?.991:.996)*(b*(1-fract)+z*fract);z=b;
   const env=Math.min(1,k/38)*Math.exp(-t*(id?1.93:.89))*Math.min(1,(N-k)/420);
   arr[k]=env*(a+.15*Math.sin(Math.PI*2*f*t)*Math.exp(-t*1.9)+.042*(Math.random()*2-1)*Math.exp(-t*115))
  }
  cache.set(key,buffer);return buffer
 }
 function select(id){
  current=id;
  const s=setups[id],item=moves.find(o=>o.name===s.name);
  if(!s.rig){
   s.rig=new T.Group();s.rig.position.copy(new T.Vector3(s.x,s.y,s.z).sub(item.home));item.group.add(s.rig);
   s.lines=s.tuning.map((f,i)=>{
    let phase=i-(s.tuning.length-1)*.5;
    const g=new T.BufferGeometry(),a=new Float32Array(49*3);
    for(let j=0;j<=48;j++){let t=j/48;a[3*j]=t*s.len;a[3*j+1]=.0022;a[3*j+2]=-phase*(s.a+(s.b-s.a)*t)}
    g.setAttribute('position',new T.BufferAttribute(a,3));
    const line=new T.Line(g,new T.LineBasicMaterial({color:0xffe8b3,transparent:true,depthWrite:false,toneMapped:false}));s.rig.add(line);
    return {line,orig:a.slice(),start:-1000}
   });
  }
  for(let i=0;i<2;i++)if(setups[i].rig)setups[i].rig.visible=i===id;
  s.rig.updateWorldMatrix(true,true);
  const target=s.rig.localToWorld(new T.Vector3(s.len*.5,0,0));
  const dist=(id?.85:1.15)*Math.max(.97,1.36/camera.aspect);
  camera.position.copy(target).add(new T.Vector3(0,dist,.3*dist).applyQuaternion(item.group.quaternion));
  camera.lookAt(target);camera.fov=id?39:44;camera.updateProjectionMatrix();camera.updateMatrixWorld();
  plane.setFromNormalAndCoplanarPoint(new T.Vector3(0,1,0).applyQuaternion(item.group.quaternion),target);
  root.querySelector('#notes').innerHTML=s.tuning.map((v,i)=>'<button data-note="'+i+'">'+('一二三四五六七'[i])+'</button>').join('');
  root.querySelectorAll('[data-note]').forEach((b,i)=>b.onclick=()=>pluck(id,i));
  root.querySelector('#other').textContent=id?'换古琴':'换琵琶';
 }
 function pluck(id,i,write=true){
  if(!live||!setups[id].tuning[i])return;
  if(current!==id)select(id);
  const line=setups[id].lines[i];line.start=performance.now();
  if(write&&record&&events.length<160)events.push([line.start-started,id,i]);
  sound();if(!audio)return;
  const src=audio.createBufferSource();src.buffer=timbre(id,i);src.connect(out);voices.add(src);src.onended=()=>voices.delete(src);src.start()
 }
 function at(e){
  const r=canvas.getBoundingClientRect();ray.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},camera);
  if(!ray.ray.intersectPlane(plane,v))return;
  const s=setups[current],u=s.rig.worldToLocal(v),frac=u.x/s.len,step=s.a+(s.b-s.a)*frac;
  if(frac<-.04||frac>1.04)return;
  const i=Math.round(-u.z/step+.5*(s.tuning.length-1));if(i<0||i>=s.tuning.length||i===lastNote)return;
  if(lastNote!==-1&&Math.abs(lastNote-i)>1){let dir=i>lastNote?1:-1;for(let k=lastNote+dir;k!==i;k+=dir)pluck(current,k)}
  pluck(current,i);lastNote=i
 }
 function stop(){queued.forEach(clearTimeout);queued=[];voices.forEach(v=>v.stop());voices.clear()}
 function endRec(){record=false;root.querySelector('#record').textContent='记谱';root.querySelector('#record').classList.remove('on')}
 return {enter(item){
  live=true;controller=new AbortController();
  const on=(el,k,f)=>el.addEventListener(k,f,{signal:controller.signal});
  root.innerHTML='<style>#notes{display:flex;gap:2px}#notes button{min-width:32px;padding:4px 8px;border:1px solid #fff4}</style><div class="tools"><span id="notes"></span><button id="other"></button><button id="record">记谱</button><button id="replay">回放</button><button id="quiet">止音</button></div>';
  select(item==='Pipa'?1:item==='Guqin'?0:current);toast('拖过琴弦或按数字键 · 可切换乐器');
  root.querySelector('#other').onclick=()=>{stop();select(1-current)};
  root.querySelector('#record').onclick=e=>{stop();if(record){endRec();toast('已记下 '+events.length+' 音');return}
     events=[];record=true;started=performance.now();e.currentTarget.textContent='停止记谱';e.currentTarget.classList.add('on')};
  root.querySelector('#quiet').onclick=stop;
  root.querySelector('#replay').onclick=()=>{endRec();stop();sound();if(!events.length){toast('先点记谱，弹一段曲子');return}
   for(let [t,id,i] of events)queued.push(setTimeout(()=>pluck(id,i,false),t-events[0][0]))};
  on(window,'keydown',e=>{if(!e.repeat&&/^[1-7]$/.test(e.key))pluck(current,+e.key-1)});
  on(canvas,'pointerdown',e=>{canvas.setPointerCapture(e.pointerId);lastNote=-1;drag=true;at(e)});
  on(canvas,'pointermove',e=>{if(drag)at(e)});
  on(canvas,'lostpointercapture',()=>drag=false);
  on(document,'visibilitychange',()=>{if(document.hidden)stop()});
  canvas.style.cursor='crosshair'
 },update(){
  const lines=setups[current].lines,t=performance.now();
  root.querySelectorAll('[data-note]').forEach((b,i)=>{
   const l=lines[i],dt=t-l.start;
   b.classList.toggle('on',dt<360);
   const p=l.line.geometry.attributes.position;
   l.line.material.opacity=.13+Math.exp(-dt*.004)*.86;
   if(dt>1620)return;
   for(let j=0;j<49;j++)p.setZ(j,l.orig[3*j+2]+.006*Math.sin(j*Math.PI/48)*Math.sin(dt*.12)*Math.exp(-dt*.0065));
   p.needsUpdate=true
  })
 },leave(){stop();live=record=drag=false;controller.abort();setups[current].rig.visible=false;root.replaceChildren()},reset(){stop();events=[]}}
}
