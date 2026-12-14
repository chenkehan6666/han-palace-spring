export function installRide({T,camera,render,swing,root,toast,pose}){
 let abort,boost=false,brake=false,side=false,track=null,az=0,el=-.085,angleText;
 function update(dt){
  const s=swing;
  const n=Math.max(1,Math.ceil(dt/.012)),d=dt/n;
  for(let k=0;k<n;k++){
   const torque=boost?Math.sign(s.vel||1)*Math.max(0,1.1-Math.abs(s.angle))*1.46:0;
   s.vel+=(-2.912*Math.sin(s.angle)-(brake?3.9:.25)*s.vel+torque)*d;
   s.angle+=s.vel*d;
   if(Math.abs(s.angle)>.93){s.angle=Math.sign(s.angle)*.93;s.vel*=-.139}
  }
  pose(s);s.group.updateWorldMatrix(true,true);
  const seat=s.anchor.clone().add(new T.Vector3(0,-3.37,0).applyQuaternion(s.group.quaternion));
  if(side){
    camera.position.set(30.52,2.09,12.45);
    camera.lookAt(27.98,2.385,8.5);
  }else{
    camera.position.copy(seat);camera.position.y+=1.068;camera.position.z+=.108-.1*Math.sin(s.angle);
    camera.rotation.set(el-.15*s.angle,az,.009*Math.sin(1.8*s.angle),'YXZ')
  }
  camera.updateMatrixWorld();angleText.textContent=Math.round(Math.abs(s.angle)*57.296)+'°'
 }
 return {enter(){
   abort=new AbortController();const listen=(e,n,f)=>e.addEventListener(n,f,{signal:abort.signal});
   root.innerHTML='<div class="tools" id="rideTools"><button class="on" id="pump">按住借力</button><button id="brake">按住收势</button><button id="side">侧面看</button><span style="min-width:3em;text-align:center" id="tilt"></span></div>';
   angleText=root.querySelector('#tilt');
   const set=(isUp,v)=>{if(isUp)boost=v;else brake=v};
   for(let id of ['pump','brake']){
    let btn=root.querySelector('#'+id);
    listen(btn,'pointerdown',e=>{btn.setPointerCapture(e.pointerId);set(id==='pump',true);if(id==='pump'&&Math.abs(swing.vel)<.08)swing.vel+=.18});
    for(let ev of ['pointercancel','pointerup','lostpointercapture'])listen(btn,ev,()=>set(id==='pump',false))
   }
   const c=render.domElement;
   listen(c,'pointerdown',e=>{track=[e.clientX,e.clientY];c.setPointerCapture(e.pointerId)});
   listen(c,'pointermove',e=>{if(track){
    az-=(e.clientX-track[0])*.005;el=T.MathUtils.clamp(el-(e.clientY-track[1])*.005,-1.43,1.31);track=[e.clientX,e.clientY]
   }});for(let k of ['pointerup','pointercancel'])listen(c,k,()=>track=null);
   for(let k of ['keydown','keyup'])listen(window,k,e=>{
    if(!['Space','KeyS','ArrowDown','KeyW','ArrowUp'].includes(e.code))return;
    e.preventDefault();set(!['KeyS','ArrowDown'].includes(e.code),k==='keydown')
   });
   listen(window,'blur',()=>boost=brake=false);
   const toggle=root.querySelector('#side');
   listen(toggle,'click',()=>{side=!side;toggle.textContent=side?'坐回去':'侧面看'});
   az=1.54;el=-.15;side=false;swing.vel+=.56;
   camera.fov=camera.aspect<1?82:72;camera.updateProjectionMatrix();update(0);
   toast('按住借力或空格 · 拖动环顾四周')
  },update,leave(){boost=brake=side=false;track=null;abort?.abort();root.replaceChildren()},reset(){swing.angle=swing.vel=0}}
}
