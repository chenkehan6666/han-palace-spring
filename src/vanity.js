// Cosmetics are painted into local textures. Selected photo bytes remain in this tab.
export function installVanity({T,camera,render,moves,root,toast}){
 const mirror=moves.find(o=>o.name==='BronzeMirror'),holder=new T.Group();
 const side=1024,el=render.domElement,ray=new T.Raycaster();
 const canvas=()=>Object.assign(document.createElement('canvas'),{width:side,height:side});
 const layers=()=>{let base=canvas(),ink=canvas(),output=canvas(),map=new T.CanvasTexture(output);map.colorSpace=T.SRGBColorSpace;
 return {base,ink,output,map,hist:[]}};
 const model=layers(),image=layers();
 let layer=model,tool=0,prev=null,pid=null,abort=null,loaded=false,on=false;
 const mat=(tex,roughness)=>new T.MeshStandardMaterial({map:tex,roughness,side:T.DoubleSide});
 // An oval porcelain practice relief. Coordinates are measured on the front of the bronze mirror.
 const points=[],uv=[],indices=[];
 const G=(x,y,a,b)=>Math.exp(-.5*((x/a)**2+(y/b)**2));
 const width=v=>Math.sqrt(Math.max(.00002,1-v*v))*(1-.16*Math.max(0,-v-.17));
 for(let j=0;j<=120;j++)for(let i=0;i<=96;i++){
  const y=j/60-1,x=(i/48-1)*width(y),u=(x+1)*.5,v=(y+1)*.5;
  let h=.039*Math.sqrt(Math.max(0,1-y*y-(x/width(y))**2*(1-y*y)));
  const a=Math.abs(x);
  h+=.010*G(x,y+.028,.098,.208)+.016*G(x,y+.195,.106,.083)+.005*G(a-.124,y+.205,.055,.047);
  h+=.004*G(a-.355,y-.135,.246,.055)-.0042*G(a-.373,y-.018,.207,.072);
  h+=.0043*G(a-.377,y-.011,.155,.036)+.005*G(a-.45,y+.178,.241,.154);
  h+=.0057*G(x,y+.451,.19,.061)+.003*G(x,y+.546,.181,.042)+.0053*G(x,y+.74,.22,.096);
  points.push(x*.116,y*.168,h);uv.push(u,v);
  const k=j*97+i;if(i*j)indices.push(k-98,k-97,k,k-98,k,k-1)
 }
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(points,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setIndex(indices);geo.computeVertexNormals();
 const mask=new T.Mesh(geo,mat(model.map,.56)),portrait=new T.Mesh(new T.PlaneGeometry(.303,.303),new T.MeshBasicMaterial({map:image.map,toneMapped:false}));
 const disk=new T.Mesh(new T.CircleGeometry(.227,80),new T.MeshStandardMaterial({color:0x485948,roughness:.32,metalness:.42,transparent:true,opacity:.32,depthWrite:false}));
 mask.castShadow=mask.receiveShadow=disk.receiveShadow=true;
 const frame=new T.Mesh(new T.TorusGeometry(.219,.002,8,96),new T.MeshStandardMaterial({color:0xeac88b,metalness:.62,roughness:.25}));
 mask.position.z=.011;portrait.position.z=.005;frame.position.z=.0015;
 holder.add(mask,disk,portrait,frame);holder.visible=false;mirror.group.add(holder);
 holder.position.copy(new T.Vector3(21.528,1.708,-9.271).sub(mirror.home));
 function face(){
  let g=model.base.getContext('2d');
  g.fillStyle='#f8dabe';g.fillRect(0,0,side,side);
  let fog=(x,y,r,color)=>{let u=g.createRadialGradient(x,y,0,x,y,r);u.addColorStop(0,color);u.addColorStop(1,'#f2c9ac00');g.fillStyle=u;g.fillRect(0,0,1024,1024)};
  fog(512,323,440,'#ffedd3');fog(512,714,223,'#ffdfc3');
  g.lineCap='round';
  function line(a,b,c,d,e,f,w,col){g.beginPath();g.moveTo(a,b);g.quadraticCurveTo(c,d,e,f);g.lineWidth=w;g.strokeStyle=col;g.stroke()}
  for(let i of [-1,1]){
    g.save();g.translate(512,0);g.scale(i,1);
    line(90,424,212,371,307,441,6,'#815b4a77');
    line(89,509,182,548,306,485,5,'#503329');line(105,489,187,518,283,483,2,'#97644485');
    for(let n=0;n<13;n++)line(285-8*n,494+n*2.15,298-8*n,494+n*2.15,303-8*n,485+n*2.26,1.75,'#553629af');
    line(25,630,38,618,63,627,6,'#9d5f51a6');
    g.beginPath();g.moveTo(0,718);g.quadraticCurveTo(46,697,76,716);g.lineTo(136,738);g.quadraticCurveTo(73,794,0,778);g.closePath();g.fillStyle='#c67d71';g.fill();
    line(0,744,68,750,136,738,3,'#7d4239');g.restore();
  }
  g.save();g.globalCompositeOperation='destination-in';g.beginPath();
  for(let j=0;j<=256;j++)g.lineTo(512+512*width(j/128-1),1024-4*j);
  for(let j=256;j>=0;j--)g.lineTo(512-512*width(j/128-1),1024-4*j);
  g.closePath();g.fillStyle='#fff';g.fill();g.restore()
 }
 face();
 function refresh(){
  let c=layer.output.getContext('2d');c.clearRect(0,0,side,side);c.drawImage(layer.base,0,0);
  c.globalCompositeOperation='source-atop';c.drawImage(layer.ink,0,0);c.globalCompositeOperation='source-over';
  mask.visible=layer===model;portrait.visible=layer===image;layer.map.needsUpdate=true;
 }
 function keep(){if(layer.hist.length>=10)layer.hist.shift();layer.hist.push(layer.ink.getContext('2d').getImageData(0,0,side,side))}
 const items=[['胭脂','#cf434d',99,.094],['口脂','#a91222',25,.47],['画眉','#352921',11,.65],['香粉','#fff4d8',85,.1],['花钿','#b52920',30,1],['卸妆','white',48,1]];
 function from(e){
  const r=el.getBoundingClientRect();
  ray.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},camera);
  const u=ray.intersectObject(layer===model?mask:portrait,false)[0]?.uv;
  return u&&[u.x*side,(1-u.y)*side]
 }
 function dab(x,y){
  let [,col,r,opacity]=items[tool],g=layer.ink.getContext('2d');
  g.save();g.translate(x,y);g.globalAlpha=opacity;
  if(tool===4){
   for(let j=0;j<5;j++){
    g.fillStyle=col;g.beginPath();g.moveTo(0,-4);g.bezierCurveTo(-12,-8,-6,-24,0,-32);g.bezierCurveTo(6,-24,12,-8,0,-4);g.fill();g.rotate(Math.PI*2/5)
   }
   g.fillStyle='#dca554';g.beginPath();g.arc(0,0,6,0,Math.PI*2);g.fill();
  }else{
   if(tool===5)g.globalCompositeOperation='destination-out';
   if(tool===2)g.scale(1,.57);
   let t=g.createRadialGradient(0,0,0,0,0,r);t.addColorStop(0,col);t.addColorStop([1,2,5].includes(tool)?.54:.19,col);t.addColorStop(1,'transparent');
   g.fillStyle=t;g.fillRect(-r,-r,2*r,2*r)
  }
  g.restore()
 }
 function down(e){
  let uv=from(e);if(!uv||e.button!==0)return;
  el.setPointerCapture(e.pointerId);pid=e.pointerId;keep();prev=uv;dab(...uv);refresh()
 }
 function move(e){
  if(pid!==e.pointerId||tool===4)return;
  let uv=from(e);if(!uv){prev=null;return}
  if(!prev)prev=uv;
  let x=uv[0]-prev[0],y=uv[1]-prev[1],n=Math.ceil(Math.hypot(x,y)/(items[tool][2]*.23));
  for(let i=1;i<=n;i++)dab(prev[0]+x*i/n,prev[1]+y*i/n);
  prev=uv;refresh()
 }
 function clear(){layer.ink.getContext('2d').clearRect(0,0,side,side);refresh()}
 function enter(){
  abort=new AbortController();on=true;holder.visible=true;
  root.innerHTML='<div class="tools" id="vanity-tools">'+items.map(([label],i)=>'<button data-brush="'+i+'">'+label+'</button>').join('')+'<button id="undoFace">撤销</button><button id="cleanFace">清空</button><button id="usePhoto">选本机照片</button><input hidden type="file" accept="image/jpeg,image/png,image/webp" id="fileFace"><button id="changeFace" hidden></button><button id="saveFace">保存</button></div>';
  const $=s=>root.querySelector('#'+s);
  function buttons(){
   root.querySelectorAll('[data-brush]').forEach((b,i)=>{b.classList.toggle('on',tool===i);b.onclick=()=>{tool=i;buttons()}});
   $('changeFace').hidden=!loaded;$('changeFace').textContent=layer===image?'立体面模':'上次照片'
  }
  $('undoFace').onclick=()=>{let last=layer.hist.pop();if(last){layer.ink.getContext('2d').putImageData(last,0,0);refresh()}};
  $('cleanFace').onclick=()=>{keep();clear()};
  $('usePhoto').onclick=()=>$('fileFace').click();
  $('changeFace').onclick=()=>{layer=layer===image?model:image;buttons();refresh()};
  $('saveFace').onclick=()=>{let a=document.createElement('a');a.href=layer.output.toDataURL();a.download='汉宫试妆.png';a.click()};
  $('fileFace').onchange=async e=>{
   const file=e.target.files[0];if(!file)return;
   try{
    let bmp=await createImageBitmap(file);if(!on){bmp.close();return}
    let g=image.base.getContext('2d'),k=Math.min(side/bmp.width,side/bmp.height),w=bmp.width*k,h=bmp.height*k;
    g.fillStyle='#19312b';g.fillRect(0,0,side,side);g.drawImage(bmp,(side-w)/2,(side-h)/2,w,h);bmp.close();
    layer=image;loaded=true;layer.hist=[];clear();buttons();toast('照片只在本页使用，刷新后清除')
   }catch{toast('无法读取，请选择 JPG、PNG 或 WebP 图片')}
  };
  buttons();refresh();
  for(let [key,fn] of [['pointerdown',down],['pointermove',move],['pointerup',()=>pid=null],['pointercancel',()=>pid=null]])el.addEventListener(key,fn,{signal:abort.signal});
  holder.updateWorldMatrix(true,true);
  const target=holder.getWorldPosition(new T.Vector3()),normal=new T.Vector3(0,0,1).applyQuaternion(mirror.group.quaternion);
  camera.position.copy(target).addScaledVector(normal,.62);
  camera.fov=Math.max(48,Math.min(84,39/camera.aspect));camera.lookAt(target);camera.updateProjectionMatrix();camera.updateMatrixWorld();
  toast('选妆品涂抹，轻点贴花钿 · 照片只在本机使用');
 }
 return {enter,leave(){on=false;pid=null;holder.visible=false;abort?.abort();root.replaceChildren()},reset(){layer.hist=[];clear()}}
}
