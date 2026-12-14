// Dynamic pigments are projected onto the actual sloped easel or horizontal open album.
export function installInk({T,render,moves,toast,camera,root},album=false){
 let anchor=moves.find(o=>o.name.startsWith(album?'OpenAlbum':'Handscroll'));
 const W=album?1440:1060,H=album?885:1200;
 function sheet(){const c=document.createElement('canvas');c.width=W;c.height=H;return c}
 const paper=sheet(),painting=sheet(),out=sheet(),mask=sheet();
 const bg=paper.getContext('2d'),g=painting.getContext('2d',{willReadFrequently:true}),o=out.getContext('2d'),pen=mask.getContext('2d');
 const texture=new T.CanvasTexture(out);texture.colorSpace=T.SRGBColorSpace;texture.anisotropy=4;texture.generateMipmaps=false;texture.minFilter=T.LinearFilter;
 const size=album?[.805,.490]:[.626,.718];
 const surface=new T.Mesh(new T.PlaneGeometry(...size),new T.MeshStandardMaterial({map:texture,roughness:.83}));
 surface.position.copy((album?new T.Vector3(17.567,1.477,-10.562):new T.Vector3(-21.986,1.668,-7.8892)).sub(anchor.home));
 surface.rotation.x=album?-Math.PI/2:Math.atan(.165);surface.receiveShadow=true;anchor.group.add(surface);
 const el=render.domElement,ray=new T.Raycaster(),brush=new T.Group();
 const nib=new T.MeshStandardMaterial({color:0x1b1511,roughness:.35});
 const pointer=new T.Mesh(new T.RingGeometry(1,1.06,40),new T.MeshBasicMaterial({color:0x934832,side:T.DoubleSide,transparent:true,opacity:.51}));
 function part(a,b,r,d,col){const m=new T.Mesh(new T.CylinderGeometry(d,r,b-a,18),typeof col==='number'?new T.MeshStandardMaterial({color:col,roughness:.42}):col);m.position.y=.5*(a+b);brush.add(m)}
 part(0,.027,.0006,.008,nib);part(.027,.052,.008,.007,0xd7b588);part(.052,.069,.0083,.0083,0x231610);part(.069,.071,.0086,.0086,0xcdab5d);part(.071,.296,.0077,.0067,0x905126);part(.296,.31,.0075,.0075,0x251b16);
 brush.rotation.set(.94,0,-1.82,'ZXY');brush.visible=pointer.visible=false;surface.add(brush,pointer);surface.visible=false;
 const shadeCanvas=document.createElement('canvas');shadeCanvas.width=shadeCanvas.height=96;
 const shadeCtx=shadeCanvas.getContext('2d'),fade=shadeCtx.createRadialGradient(48,48,0,48,48,48);
 fade.addColorStop(0,'rgba(42,22,8,.45)');fade.addColorStop(.48,'rgba(42,22,8,.19)');fade.addColorStop(1,'rgba(42,22,8,0)');
 shadeCtx.fillStyle=fade;shadeCtx.fillRect(0,0,96,96);
 const shade=new T.Mesh(new T.PlaneGeometry(.109,.026),new T.MeshBasicMaterial({map:new T.CanvasTexture(shadeCanvas),transparent:true,depthWrite:false}));
 shade.rotation.z=-.36;shade.visible=false;surface.add(shade);
 const palette=[['松烟','#221e19'],['赭石','#804632'],['朱砂','#ad2f25'],['花青','#375969'],['石绿','#426f58'],['藤黄','#c28d36'],['白粉','#fff4dc']];
 let brushId=0,r=album?14:10,mode=0,stroke=null,history=[],abort,dirty=false,guide=album;
 let s=41;const rnd=()=>((s=Math.imul(s,1664525)+1013904223|0)>>>0)/4294967296;
 const grain=bg.createImageData(W,H);
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  let a=(y*W+x)*4,v=17*(rnd()-.5)+1.45*Math.cos(.05*y)+1.7*Math.sin(x*.457)*Math.sin(y*.31);
  if(album)v-=34*Math.exp(-Math.abs(x-W/2)/16);
  grain.data.set([238+v,221+v,185+v,255],a)
 }
 bg.putImageData(grain,0,0);
 for(let j=0;j<4100;j++){
  let x=W*rnd(),y=H*rnd();bg.beginPath();bg.moveTo(x,y);bg.lineTo(x+rnd()*17,y+rnd()*5-2);bg.strokeStyle=rnd()<.5?'#e3b67048':'#ffffff50';bg.lineWidth=.62;bg.stroke()
 }
 if(album){
  bg.strokeStyle='#8f6443';bg.lineWidth=2;
  for(let i of [40,W/2+40]){bg.strokeRect(i,51,W/2-80,H-102);for(let j=1;j<5;j++){bg.beginPath();bg.moveTo(i+128*j,52);bg.lineTo(i+128*j,H-52);bg.stroke()}}
 }
 function update(){
  o.drawImage(paper,0,0);
  if(guide){
   o.save();o.fillStyle='#6c4e3952';o.textAlign='center';
   if(album){
    const text='春眠不觉晓处处闻啼鸟夜来风雨声花落知多少';
    o.font='96px "Kaiti SC","STKaiti","Songti SC",serif';
    [...text].forEach((v,i)=>o.fillText(v,W-104-Math.floor(i/5)*128,167+i%5*154));
   }else{
    o.lineWidth=2;o.strokeStyle='#6a534569';o.setLineDash([6,6]);o.beginPath();o.moveTo(221,1030);o.bezierCurveTo(401,893,287,363,884,266);o.stroke();
    for(let [x,y] of [[375,648],[471,515],[645,352],[732,305],[843,274]]){
     for(let i=0;i<5;i++){let t=i*Math.PI*.4;o.beginPath();o.arc(x+42*Math.cos(t),y+42*Math.sin(t),31,0,Math.PI*2);o.stroke()}
    }
   }o.restore()
  }
  o.drawImage(painting,0,0);texture.needsUpdate=true
 }
 function sample(e){
  let a=el.getBoundingClientRect();
  ray.setFromCamera({x:2*(e.clientX-a.left)/a.width-1,y:1-2*(e.clientY-a.top)/a.height},camera);
  let uv=ray.intersectObject(surface,false)[0]?.uv;
  brush.visible=pointer.visible=shade.visible=!!uv;if(!uv)return;
  const dragX=T.MathUtils.clamp((uv.x-.5)*size[0]-brush.position.x,-.026,.026);
  const dragY=T.MathUtils.clamp((uv.y-.5)*size[1]-brush.position.y,-.026,.026);
  brush.rotation.z=-1.82-(stroke?dragY*8:0);brush.rotation.x=.94+(stroke?dragX*4:0);
  brush.position.set((uv.x-.5)*size[0],(uv.y-.5)*size[1],.001);
  shade.position.set(brush.position.x+.03,brush.position.y-.011,.00035);
  pointer.position.copy(brush.position);pointer.scale.setScalar(r*size[0]/W);return [uv.x*W,(1-uv.y)*H]
 }
 function keep(){if(history.length>=12)history.shift();history.push(g.getImageData(0,0,W,H))}
 function dab(x,y,w,alpha){
  g.save();g.globalAlpha=alpha;
  if(mode===2){g.globalCompositeOperation='destination-out';g.beginPath();g.arc(x,y,w*1.6,0,2*Math.PI);g.fill()}
  else{g.translate(x,y);g.rotate(-.58);g.scale(1.03,.76);g.drawImage(mask,0,0,120,120,-w,-w,2*w,2*w)}
  g.restore()
 }
 function load(){
  pen.clearRect(0,0,120,120);const col=palette[brushId][1];nib.color.set(col);
  let grad=pen.createRadialGradient(60,60,0,60,60,60);
  grad.addColorStop(0,col);grad.addColorStop(mode===1?.18:.7,col+'d9');grad.addColorStop(1,col+'00');
  pen.fillStyle=grad;pen.fillRect(0,0,120,120)
 }
 function down(e){
  let uv=sample(e);if(!uv||e.button!==0)return;
  keep();dirty=true;stroke={uv,t:e.timeStamp,id:e.pointerId,w:r*.43,n:0};el.setPointerCapture(e.pointerId);
  dab(...uv,stroke.w,mode===1?.18:.91);update()
 }
 function move(e){
  let uv=sample(e);if(!stroke||stroke.id!==e.pointerId)return;
  if(!uv){stroke.uv=null;return}
  if(!stroke.uv)stroke.uv=uv;
  let dx=uv[0]-stroke.uv[0],dy=uv[1]-stroke.uv[1],d=Math.hypot(dx,dy);
  let speed=d/Math.max(e.timeStamp-stroke.t,1);
  let w=r*(e.pointerType==='pen'?Math.max(.22,e.pressure*1.75):.39+.72/(1+speed*.39));
  w=stroke.w*.21+w*.79;
  let n=Math.max(1,Math.ceil(d/Math.max(.8,r*.23)));
  for(let k=1;k<=n;k++){
   let t=k/n;dab(stroke.uv[0]+dx*t,stroke.uv[1]+dy*t,(stroke.w+(w-stroke.w)*t)*(.92+.11*rnd()),mode===1?.079:.56);
  }
  stroke.uv=uv;stroke.t=e.timeStamp;stroke.w=w;update()
 }
 // Only ink strokes are retained. The paper, study guide and all photo inputs are excluded.
 const draftKey='spring-drawing-v1-'+(album?'album':'easel');
 let saving,revision=0;
 function keepDraft(){
  if(!dirty)return;
  clearTimeout(saving);revision++;
  saving=setTimeout(()=>{
   try{localStorage.setItem(draftKey,painting.toDataURL('image/png'))}
   catch{if(surface.visible)toast('浏览器无法暂存，请用「保存」导出作品')}
  },260)
 }
 function recover(){
  let saved;try{saved=localStorage.getItem(draftKey)}catch{}
  if(!saved?.startsWith('data:image/png;base64,'))return;
  const photo=new Image();
  photo.onload=()=>{
   if(dirty||revision||photo.width!==W||photo.height!==H)return;
   g.drawImage(photo,0,0);dirty=true;guide=false;update();surface.visible=true
  };
  photo.src=saved
 }
 function enter(){
  surface.visible=true;surface.updateWorldMatrix(true,true);abort=new AbortController();
  root.innerHTML='<div class="tools" id="inks">'+palette.map(([n,c],i)=>'<button class="swatch" data-ink="'+i+'" style="background:'+c+'" title="'+n+'" aria-label="'+n+'"></button>').join('')+'<input style="width:80px;accent-color:#ecd198" aria-label="笔锋粗细" type="range" min="3" max="56" value="'+r+'"><button id="wash">淡染</button><button id="dry">擦除</button><button id="guide">临摹</button><button id="undoInk">撤销</button><button id="freshInk">换纸</button><button id="saveInk">保存</button></div>';
  const $=s=>root.querySelector('#'+s);
  function sync(){
   root.querySelectorAll('[data-ink]').forEach((b,i)=>{b.classList.toggle('on',i===brushId&&mode!==2);b.onclick=()=>{brushId=i;if(mode===2)mode=0;sync()}});
   for(let [key,i] of [['wash',1],['dry',2]]){$(key).classList.toggle('on',mode===i);$(key).onclick=()=>{mode=mode===i?0:i;sync()}}
   $('guide').classList.toggle('on',guide);load();update()
  }
  sync();
  root.querySelector('input').oninput=e=>r=+e.target.value;
  $('guide').onclick=()=>{guide=!guide;sync()};
  $('undoInk').onclick=()=>{if(history.length){g.putImageData(history.pop(),0,0);update();keepDraft()}};
  $('freshInk').onclick=()=>{keep();g.clearRect(0,0,W,H);guide=false;dirty=true;sync();keepDraft()};
  $('saveInk').onclick=()=>{let a=document.createElement('a');a.href=out.toDataURL();a.download=album?'春晓字帖.png':'绢本写意.png';a.click()};
  function finish(){if(stroke){stroke=null;keepDraft()}}
  for(let [k,f] of [['pointerdown',down],['pointermove',move],['pointerup',finish],['pointercancel',finish]])el.addEventListener(k,f,{signal:abort.signal});
  const pos=surface.getWorldPosition(new T.Vector3());
  camera.position.copy(pos).addScaledVector(new T.Vector3(0,0,1).applyQuaternion(surface.getWorldQuaternion(new T.Quaternion())),album?1:1.15);
  if(album)camera.position.z+=.134;
  camera.lookAt(pos);camera.fov=Math.min(96,Math.max(album?42:46,(album?50:35)/camera.aspect));camera.updateProjectionMatrix();camera.updateMatrixWorld();
  el.style.cursor='crosshair';toast(album?'依浅字临写，也可点「换纸」自由挥毫':'选色落笔 · 快行收细，慢行洇开')
 }
 return {recover,enter,leave(){if(stroke)keepDraft();stroke=null;abort?.abort();brush.visible=pointer.visible=shade.visible=false;surface.visible=dirty;root.replaceChildren()},reset(){history=[];g.clearRect(0,0,W,H);dirty=false;surface.visible=false}}
}
export function installAlbum(ctx){return installInk(ctx,true)}
