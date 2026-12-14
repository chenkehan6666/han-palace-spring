// Real-time silk stitches on the wooden frame in the handscroll scene.
// Needlework on a conforming 3-D silk ground. One drawing unit is a metre.
export function installStitch({T,scene,camera,render,moves,root,toast,leave:exit}) {
  const canvas=render.domElement,V=T.Vector3,PI=Math.PI,TAU=2*PI;
  const clamp=(n,lo,hi)=>Math.max(lo,Math.min(hi,n));
  const palette=['#d84442','#ed8274','#ffc5a4','#fff1c9','#eab34c','#7f9e62','#356654','#659da0','#68425a'];
  const names=['朱砂','海棠','桃红','月白','秋香','竹青','松绿','石青','丁香'];
  const pigments=palette.map(s=>new T.Color(s));
  const between=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
  const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
  const add=(a,angle,r)=>[a[0]+Math.cos(angle)*r,a[1]+Math.sin(angle)*r];
  const H=(x,z)=>.014*(x/.875)**6+.002*Math.sin(21*x-2*z)*Math.cos(4*z);
  const key='palace.silk.3';
  const ray=new T.Raycaster(),ndc=new T.Vector2(),local=new T.Group();
  const flank=new T.Group(), guides=new T.Group(), hints=new T.Group();
  local.name='Needlework • silk and stitches';local.add(flank,guides,hints);
  let base,ground,needle,hole,cursor,tail,card,threadMat,traceMat,controller,lastCursor;
  let color=0,mode=0,guide=true,zoom=1,at=[0,0],running=false,pen=null,held=null;
  let history=[],made=[],patterns=[],done=0;
  // The mesh follows the roller lift and slight sag of the Blender original.
  function silk() {
    const nx=1024,ny=512,texels=new Uint8Array(nx*ny*4),normals=new Uint8Array(nx*ny*4);
    let state=419;
    function rand(){state=(Math.imul(1664525,state)+1013904223)>>>0;return state/4294967296}
    const warp=Array.from({length:nx},()=>rand()),weft=Array.from({length:ny},()=>rand());
    for(let y=0;y<ny;y++)for(let x=0;x<nx;x++){
      const a=(x&3)*PI/2,b=(y&3)*PI/2,j=4*(y*nx+x),up=((x>>2)^(y>>2))&1;
      const k=(up?Math.sin(a):Math.sin(b))*.098+1.01+.069*(rand()-.5)+.097*(warp[x]+weft[y]-1);
      const dap=.036*Math.cos(TAU*(x/128+y/128))*Math.sin(TAU*(x/256-y/128));
      texels[j]=73*k+dap*92;texels[j+1]=113*k+dap*147;texels[j+2]=95*k+dap*129;texels[j+3]=255;
      normals[j]=128+(up?46:6)*Math.cos(a);normals[j+1]=128+(up?6:46)*Math.cos(b);
      normals[j+2]=242;normals[j+3]=255;
    }
    function tex(buf,srgb){
      const t=new T.DataTexture(buf,nx,ny,T.RGBAFormat);t.wrapS=t.wrapT=T.RepeatWrapping;
      t.repeat.set(3,2.5);t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;
      t.magFilter=T.LinearFilter;t.anisotropy=4;if(srgb)t.colorSpace=T.SRGBColorSpace;
      t.needsUpdate=true;return t
    }
    let geo=new T.PlaneGeometry(1.694,.657,92,42);geo.rotateX(-PI/2);
    let s=geo.attributes.position;
    for(let k=0;k<s.count;k++)s.setY(k,H(s.getX(k),s.getZ(k)));
    geo.computeVertexNormals();
    let mat=new T.MeshPhysicalMaterial({map:tex(texels,true),normalMap:tex(normals,false),roughness:.76,
      sheen:.47,sheenColor:new T.Color(0x82a18b),sheenRoughness:.64,side:T.DoubleSide});
    ground=new T.Mesh(geo,mat);ground.receiveShadow=true;ground.name='Tensioned silk';local.add(ground);
    ground.updateWorldMatrix(true,false);
    const rim=[];
    for(let sg of [-1,1]){
      for(let t of [.314,.305])rim.push([[-.842,t*sg],[.842,t*sg],4,.00133,1]);
      for(let i=0;i<67;i++){
        let x=-.833+i*.0248;
        rim.push([[x,.319*sg],[x+.011,.323*sg],3,.00087,1]);
      }
    }
    local.add(batch(rim));
  }
  // Thread paths are packed into a single indexed mesh per gesture. Vertex colour
  // follows the individual strands, dimming along the flanks and punctures.
  function batch(paths,depth=0) {
    let pos=[],colors=[],idx=[];
    for(let [a,b,t,r=.0022,light=1,h=.0016] of paths){
      const L=dist(a,b);if(L<1e-5)continue;
      const n=clamp(Math.ceil(L/.012),4,136),nx=-(b[1]-a[1])/L,nz=(b[0]-a[0])/L;
      const sides=7,c=pigments[t],first=pos.length/3;
      for(let j=0;j<=n;j++){
        const f=j/n,arch=Math.sin(f*PI),p=between(a,b,f);
        const center=H(...p)+depth+r*.63-.0011+(h+.0008)*Math.pow(Math.max(0,arch),.52);
        const k=r*(.66+.34*Math.pow(arch,.32));
        for(let i=0;i<sides;i++){
          const ang=i*TAU/sides,u=Math.cos(ang),v=Math.sin(ang),slip=.00023*Math.sin(8*f+t)*arch;
          pos.push(p[0]+nx*(u*k+slip),center+v*k*.71,p[1]+nz*(u*k+slip));
          const shade=light*(.69+.35*v+.054*Math.cos(i*2.2-.8*j))*(.76+.24*Math.pow(arch,.3));
          colors.push(c.r*shade,c.g*shade,c.b*shade);
          if(j){
            let e=first+(j-1)*sides+i,q=first+(j-1)*sides+(i+1)%sides;
            idx.push(e,e+sides,q,q,e+sides,q+sides)
          }
        }
      }
    }
    let g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(colors,3));
    g.setIndex(idx);g.computeVertexNormals();
    let m=new T.Mesh(g,threadMat);m.receiveShadow=true;m.name='Floss';return m
  }
  function petal(a,b,c,w,density=1){
    let paths=[],theta=Math.atan2(b[1]-a[1],b[0]-a[0]),L=dist(a,b);
    const n=clamp(Math.ceil(2*w/.00276*density),6,36);
    for(let j=0;j<=n;j++){
      const s=2*j/n-1,round=Math.sqrt(1-s*s);
      const from=add(add(a,theta,L*.18*(1-round)),theta+PI/2,s*w*.18);
      const to=add(add(b,theta,-L*(.41*(1-round)+.024*Math.cos(s*10))),theta+PI/2,s*w);
      for(const p of [from,to]){p[0]=clamp(p[0],-.84,.84);p[1]=clamp(p[1],-.302,.302)}
      paths.push([from,to,c,Math.min(.00258,1.27*w/n),.76+.48*round+.065*Math.cos(j*3.8),.0016+round*w*.097]);
    }
    return paths
  }
  function design(){
    const list=[];
    function bloom(a,r,outer,inside){
      let phi=a[0]*13.3;
      for(let [n,k,width,m,delta] of [[10,1,.30,outer,0],[8,.69,.25,inside,.23],[6,.42,.19,outer,.53]]){
        for(let j=0;j<n;j++){
          let ang=phi+j*TAU/n+delta;
          let paths=petal(add(a,ang,r*k*.15),add(a,ang,r*k*(.94+.08*Math.sin(j*13.44))),m,r*width);
          list.push({name:'花瓣',paths,anchor:[a,add(a,ang,r*k)],depth:(1-k)*.006})
        }
      }
      let paths=[];
      for(let j=0;j<21;j++){
        let t=j*2.4,p=add(a,t,r*.15*Math.sqrt(j/21));
        paths.push([add(p,t,-.003),add(p,t,.003),j%3===0?3:4,.0029,1.17,.003])
      }
      list.push({name:'花蕊',paths,anchor:[a,add(a,0,.015)],depth:.006});
    }
    function leaf(a,b){
      const v=petal(a,b,5,dist(a,b)*.211);
      v.forEach((l,j)=>{if(j<v.length/2)l[2]=6});
      v.push([a,b,5,.00154,1.32,.005]);list.push({name:'叶片',paths:v,anchor:[a,b]})
    }
    function stem(a,b,c){
      let paths=[],q=[a];
      for(let j=1;j<=16;j++){
        const t=j/16,e=between(between(a,b,t),between(b,c,t),t);
        q.push(e);paths.push([q[j-1],e,6,.0032,1.13,.0015])
      }
      list.push({name:'枝蔓',paths,anchor:[a,c]});return q
    }
    const A=[-.492,.025],B=[-.06,-.04],C=[.437,.039];
    const vine=stem([-.768,.161],[-.675,-.084],A);
    leaf(vine[5],[-.739,-.071]);leaf(vine[10],[-.687,-.17]);leaf(vine[9],[-.525,.228]);
    bloom(A,.133,3,2);
    let center=stem(A,[-.234,.283],B);
    leaf(center[7],[-.286,.243]);leaf(center[9],[-.302,.006]);leaf(center[13],[.055,.205]);
    const back=stem(center[8],[-.226,-.112],[-.383,-.213]);
    leaf(back[11],[-.207,-.233]);leaf(back[14],[-.508,-.176]);
    bloom(B,.189,1,0);
    let right=stem(B,[.154,-.248],C);
    leaf(right[8],[.103,-.251]);leaf(right[11],[.33,-.223]);leaf(right[12],[.189,.101]);
    const end=stem(C,[.62,.252],[.771,-.113]);
    leaf(end[6],[.499,.251]);leaf(end[8],[.692,.181]);leaf(end[12],[.526,-.136]);
    bloom(C,.144,2,3);bloom(end[16],.070,0,1);
    return list
  }
  function disposeGroup(g){
    for(let m of [...g.children]){m.geometry?.dispose();g.remove(m)}
  }
  function trace(){
    disposeGroup(guides);if(!guide)return;
    const pos=[];
    function dash(a,b){
      const L=dist(a,b), n=Math.max(1,Math.round(L/.008));
      for(let j=0;j<n;j++)for(const k of [0,.68]){
        const p=between(a,b,(j+k)/n);
        pos.push(p[0],H(...p)+.001,p[1])
      }
    }
    for(const item of patterns.slice(done)){
      const lines=item.paths;
      if(item.name==='枝蔓'){for(const [a,b] of lines)dash(a,b);continue}
      if(item.name==='花蕊')continue;
      let count=lines.length-(item.name==='叶片'?1:0);
      dash(...lines[0].slice(0,2));dash(...lines[count-1].slice(0,2));
      for(let i=1;i<count;i++)dash(lines[i-1][1],lines[i][1])
    }
    if(pos.length){
      const geo=new T.BufferGeometry();
      geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
      guides.add(new T.LineSegments(geo,traceMat))
    }
  }
  function marker(col,r){
    let m=new T.Mesh(new T.TorusGeometry(r,.00136,6,22),new T.MeshBasicMaterial({color:col,depthTest:false}));
    m.rotation.x=-PI/2;m.renderOrder=13;m.visible=false;hints.add(m);return m
  }
  function setup(){
    base=moves.find(o=>o.name==='Silk_frame');
    if(!base)throw Error('绣架未载入');
    local.position.set(-5.425-base.home.x,1.461-base.home.y,-9.635-base.home.z);
    base.group.add(local);local.updateWorldMatrix(true,true);
    threadMat=new T.MeshPhysicalMaterial({vertexColors:true,roughness:.39,sheen:.58,
      sheenColor:new T.Color(0xffdfbf),sheenRoughness:.41,side:T.DoubleSide});
    traceMat=new T.LineBasicMaterial({color:0xffe4ad,transparent:true,opacity:.57,depthWrite:false});
    silk();patterns=design();
    needle=new T.Group();hints.add(needle);needle.visible=false;
    const steel=new T.MeshStandardMaterial({color:0xe7eddc,roughness:.17,metalness:.79});
    const shaft=new T.Mesh(new T.CylinderGeometry(.00205,.00025,.119,12),steel);
    shaft.position.y=.0595;needle.add(shaft);
    const eye=new T.Mesh(new T.TorusGeometry(.0035,.00115,6,20),steel);
    eye.scale.y=1.88;eye.position.y=.125;needle.add(eye);
    needle.rotation.z=-.77;needle.rotation.x=.37;
    hole=marker(0xffd899,.0085);cursor=marker(0xfff4e6,.006);
    let seq;
    try{seq=JSON.parse(localStorage.getItem(key))}catch{}
    if(!Array.isArray(seq))seq=Array.from({length:29},()=>({auto:true}));
    for(let e of seq.slice(0,1500)){
      if(e&&e.auto&&patterns[done] || e&&valid(e.a)&&valid(e.b)&&pigments[e.c])commit(e,false)
    }
  }
  const valid=p=>Array.isArray(p)&&Number.isFinite(p[0])&&Number.isFinite(p[1])&&Math.abs(p[0])<.841&&Math.abs(p[1])<.303;
  function commit(e,anim=true){
    if(history.length>=1500){toast('已达本绷针数上限');return}
    let data;
    if(e.auto){data=patterns[done++];}
    else data={paths:e.m===2?petal(e.a,e.b,e.c,clamp(dist(e.a,e.b)*.23,.008,.051)): [[e.a,e.b,e.c,.00227,1,.0021]]};
    const mesh=batch(data.paths,data.depth||0);mesh.userData.n=data.paths.length;flank.add(mesh);
    made.push(mesh);history.push(e);
    if(anim){
      const g=mesh.geometry,N=g.index.count,start=performance.now();
      function pull(t){
        if(!mesh.parent||!running){g.setDrawRange(0,N);return}
        const k=clamp((t-start)/(e.auto||e.m===2?395:155),0,1);
        g.setDrawRange(0,3*Math.floor(k*N/3));if(k<1)requestAnimationFrame(pull)
      }
      if(!matchMedia('(prefers-reduced-motion: reduce)').matches)pull(start);
      sync()
    }
  }
  function save(){try{localStorage.setItem(key,JSON.stringify(history))}catch{}}
  function sync(){
    save();trace();
    if(!running)return;
    const $=s=>card.querySelector(s);
    $('.s-count').textContent=made.reduce((s,m)=>s+m.userData.n,0)+' 针';
    $('.s-msg').textContent=pen?'再点布面落针':mode===2?'两点间铺满缎面':mode===1?'依次点击连续走针':'点布面出针，再点落针';
    $('.s-auto').textContent=done>=patterns.length?'花样已成':'绣一组 · '+patterns[done].name;
    $('.s-auto').disabled=done>=patterns.length;
    $('.s-back').disabled=!pen&&!history.length;
    $('.s-draw').classList.toggle('on',guide);
    card.querySelectorAll('[data-mode]').forEach(b=>b.classList.toggle('on',+b.dataset.mode===mode));
    card.querySelectorAll('[data-tone]').forEach(b=>{b.classList.toggle('on',+b.dataset.tone===color);b.setAttribute('aria-pressed',String(+b.dataset.tone===color))});
  }
  function unpin(){
    pen=null;hole.visible=false;
    if(tail){hints.remove(tail);tail.geometry.dispose();tail=null}
  }
  function clear(){
    unpin();disposeGroup(flank);history=[];made=[];done=0;sync()
  }
  function undo(){
    if(pen){unpin();if(mode!==1){sync();return}}
    const e=history.pop();if(e){let m=made.pop();flank.remove(m);m.geometry.dispose();if(e.auto)done--}
    sync()
  }
  function point(e){
    const r=canvas.getBoundingClientRect();ndc.set(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height);
    ray.setFromCamera(ndc,camera);let hit=ray.intersectObject(ground,false)[0];if(!hit)return null;
    const p=local.worldToLocal(hit.point.clone());return [clamp(p.x,-.837,.837),clamp(p.z,-.3,.3)]
  }
  function hover(p){
    lastCursor=p;needle.visible=cursor.visible=!!p;
    if(tail){hints.remove(tail);tail.geometry.dispose();tail=null}
    if(!p)return;
    needle.position.set(p[0],H(...p)+.001,p[1]);
    cursor.position.copy(needle.position);
    if(pen&&dist(pen,p)>.002){
      tail=batch([[pen,p,color,.0019,1.19,clamp(dist(pen,p)*.26,.02,.076)]]);
      hints.add(tail)
    }
  }
  function tap(p){
    if(!p){toast('请点绷架中央的绣绢');return}
    if(!pen){pen=p;hole.position.set(p[0],H(...p)+.001,p[1]);hole.visible=true;sync();return}
    if(dist(pen,p)<.004){unpin();sync();return}
    let a=pen;unpin();if(mode===1){pen=p;hole.position.set(p[0],H(...p)+.001,p[1]);hole.visible=true}
    commit({a,b:p,c:color,m:mode})
  }
  function lens(){
    const ratio=camera.aspect,portrait=ratio<.86;
    const q=new T.Quaternion();local.getWorldQuaternion(q);
    const target=local.localToWorld(new V(at[0],0,at[1]));
    // Keep the eye below the ceiling even on tall mobile screens.
    const span=portrait?Math.max(.944/ratio,2.62):Math.max(1.21,2.14/ratio);
    const fov=Math.max(34,Math.atan(span/3.44)*360/PI);
    const reach=span/(2*Math.tan(fov*PI/360)*zoom);
    let pos=portrait?new V(.19,.982,0):new V(0,.952,.307);
    camera.position.copy(target).addScaledVector(pos.applyQuaternion(q),reach);
    const up=portrait?new V(-1,0,0):new V(0,0,-1);
    const old=camera.up.clone();camera.up.copy(up.applyQuaternion(q));camera.lookAt(target);camera.up.copy(old);
    camera.fov=fov;camera.updateProjectionMatrix();camera.updateMatrixWorld();
  }
  function magnify(z,p){
    const n=clamp(z,1,3.5);
    if(p){at=between(at,p,1-zoom/n)}
    zoom=n;
    at[0]=clamp(at[0],-.85*(1-1/n),.85*(1-1/n));at[1]=clamp(at[1],-.33*(1-1/n),.33*(1-1/n));
    lens()
  }
  function panel(){
    card=document.createElement('div');card.className='stitch-ui';
    card.innerHTML='<style>'+
    '.stitch-ui .tools{display:flex;align-items:center;justify-content:center;flex-wrap:wrap;max-width:96vw;row-gap:4px;pointer-events:auto}'+
    '.stitch-ui button{white-space:nowrap;min-height:30px}.stitch-ui .swatch{border-radius:50%;width:24px;height:24px;min-height:24px;padding:0;border:1px solid #fff5}.stitch-ui .swatch.on{outline:2px solid #fce7ae;outline-offset:2px}'+
    '.stitch-ui .si-row{display:flex;align-items:center;gap:6px;flex-wrap:nowrap}.stitch-ui .s-status{display:flex;align-items:center;gap:12px;font-size:13px;color:#ffebbf;white-space:nowrap;pointer-events:none;position:fixed;top:6%;left:50%;transform:translateX(-50%);padding:8px 15px;border-radius:22px;background:#132924d9;letter-spacing:.06em}'+
    '.stitch-ui .s-count{font-variant-numeric:tabular-nums;color:#ffc77b}.stitch-ui button:disabled{opacity:.48}.stitch-ui .s-zoom{min-width:28px}'+
    '@media(max-width:800px){.stitch-ui .tools{width:94vw;gap:5px!important;padding:5px 6px!important}.stitch-ui .tools button{font-size:12px;padding:4px 6px}.stitch-ui .tools .swatch{width:21px;height:21px;padding:0}.stitch-ui .s-status{top:12%;font-size:11px}.stitch-ui .si-row{gap:4px}}'+
    '</style><div class="s-status"><span class="s-count"></span><span class="s-msg"></span></div>'+
    '<div class="tools"><span class="si-row">'+palette.map((c,i)=>'<button data-tone="'+i+'" title="'+names[i]+'" aria-label="'+names[i]+'" class="swatch" style="background:'+c+'"></button>').join('')+'</span>'+
    '<span class="si-row"><button data-mode="0">单针</button><button data-mode="1">连针</button><button data-mode="2">缎绣</button></span>'+
    '<span class="si-row"><button class="s-draw">底稿</button><button class="s-auto"></button></span>'+
    '<span class="si-row"><button class="s-zoom" data-zoom="-1" aria-label="缩小">−</button><button class="s-zoom" data-zoom="1" aria-label="放大">＋</button><button class="s-back">撤销</button><button class="s-clear">清空</button></span></div>';
    root.appendChild(card);
    let armed=0;
    card.onclick=e=>{
      const b=e.target.closest('button');if(!b||b.disabled)return;
      if(b.dataset.tone!==undefined){color=+b.dataset.tone;hover(lastCursor)}
      else if(b.dataset.mode!==undefined){unpin();mode=+b.dataset.mode}
      else if(b.dataset.zoom)magnify(zoom*(+b.dataset.zoom>0?1.4:1/1.4),pen||lastCursor);
      else if(b.classList.contains('s-draw'))guide=!guide;
      else if(b.classList.contains('s-auto')){unpin();commit({auto:true});return}
      else if(b.classList.contains('s-back')){undo();return}
      else if(b.classList.contains('s-clear')){
        if(performance.now()<armed){clear();armed=0;b.textContent='清空';return}
        b.textContent='确认清空';armed=performance.now()+2500;setTimeout(()=>b.textContent='清空',2550)
      }
      sync()
    };
  }
  let oldCursor,oldTouch;
  function enter(){
    if(running)return;
    if(!ground)setup();
    running=true;oldCursor=canvas.style.cursor;oldTouch=canvas.style.touchAction;
    canvas.style.touchAction='none';canvas.style.cursor='crosshair';
    hints.visible=true;guides.visible=true;zoom=1;at=[0,0];lens();panel();sync();
    controller=new AbortController();
    const listen=(el,k,fn)=>el.addEventListener(k,fn,{capture:true,passive:false,signal:controller.signal});
    function stop(e){e.stopImmediatePropagation();if(e.cancelable)e.preventDefault()}
    listen(canvas,'pointerdown',e=>{
      stop(e);if(held||e.button!==0)return;
      held={id:e.pointerId,x:e.clientX,y:e.clientY,start:point(e),offset:at.slice()};
      canvas.setPointerCapture(e.pointerId);hover(held.start)
    });
    listen(canvas,'pointermove',e=>{
      stop(e);if(held&&e.pointerId!==held.id)return;
      if(held&&zoom>1&&Math.hypot(e.clientX-held.x,e.clientY-held.y)>8){
        held.drag=true;let p=point(e);
        if(p&&held.start){at[0]+=held.start[0]-p[0];at[1]+=held.start[1]-p[1];magnify(zoom)}
        hover(null);return
      }
      hover(point(e))
    });
    listen(canvas,'pointerup',e=>{
      stop(e);if(!held||e.pointerId!==held.id)return;
      let p=point(e),h=held;held=null;
      if(!h.drag){
        if(!pen&&h.start&&p&&dist(h.start,p)>.022&&Math.hypot(e.clientX-h.x,e.clientY-h.y)>9)tap(h.start);
        tap(p)
      }
      hover(e.pointerType==='touch'?null:p)
    });
    listen(canvas,'pointerleave',()=>hover(null));
    listen(canvas,'pointercancel',e=>{if(held?.id===e.pointerId)held=null;hover(null)});
    listen(canvas,'wheel',e=>{stop(e);magnify(zoom*Math.exp(-e.deltaY*.002),point(e));hover(point(e))});
    listen(window,'resize',()=>{requestAnimationFrame(()=>{if(running)lens()})});
    listen(window,'keydown',e=>{
      if(e.key==='Escape'&&pen){stop(e);unpin();sync()}
      if((e.metaKey||e.ctrlKey)&&e.code==='KeyZ'){stop(e);undo()}
    });
  }
  function leave(){
    if(!running)return;
    running=false;controller.abort();hover(null);unpin();guides.visible=false;hints.visible=false;
    if(held&&canvas.hasPointerCapture(held.id))canvas.releasePointerCapture(held.id);
    canvas.style.cursor=oldCursor;canvas.style.touchAction=oldTouch;held=null;
    card.remove();card=null
  }
  function reset(){
    if(ground)clear();
    else try{localStorage.removeItem(key)}catch{}
  }
  function prepare(){
    if(!ground){setup();guides.visible=false;hints.visible=false}
  }
  return {enter,leave,reset,prepare}
}

