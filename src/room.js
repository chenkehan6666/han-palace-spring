// Four bands of diffuse occlusion, keyed to actual object heights in the current hall.
// Each frame of the shadow field is shared by the main camera and its reflections.
export function roomShading(T,moves,touch,lite){
 const w=touch||lite?448:896,h=w*5/8,pix=new Uint8Array(w*h*4);
 const map=new T.DataTexture(pix,w,h,T.RGBAFormat);
 map.magFilter=map.minFilter=T.LinearFilter;map.needsUpdate=true;
 const hub=new T.Vector3(0,0,0);
 let lastRoom=null,stamp=0,refresh=true;
 const m=w/16, box=new T.Box3(),half=new T.Vector3();
 function footprint(x,z,rx,rz,k,density,ux=1,uz=0){
  const u=w*.5+(x-hub.x)*m,v=h*.5+(z-hub.y)*m;
  const a=Math.max(1.4,m*rx),b=Math.max(1.4,m*rz);
  const X=Math.abs(ux)*a+Math.abs(uz)*b,Y=Math.abs(uz)*a+Math.abs(ux)*b;
  const left=Math.max(0,Math.floor(u-X)),right=Math.min(w-1,Math.ceil(u+X));
  const bottom=Math.min(h-1,Math.ceil(v+Y));
  for(let j=Math.max(0,Math.floor(v-Y));j<=bottom;j++)for(let i=left;i<=right;i++){
   const dx=i+.5-u,dz=j+.5-v;
   const a1=(dx*ux+dz*uz)/a,b1=(dz*ux-dx*uz)/b;
   const s=1-a1*a1-b1*b1;if(s<=0)continue;
   let idx=(j*w+i)*4+k;
   pix[idx]+=(255-pix[idx])*density*s*s;
  }
 }
 function update(key,dirty,t){
  refresh=refresh||!!dirty;
  if(lastRoom===key&&(!refresh||t-stamp<.085))return;
  lastRoom=key;stamp=t;refresh=false;
  if(!key){hub.z=0;return}
  hub.set(key===3?20:key===7?-20:key===4?2:0,key===4?7.5:-8,1);
  pix.fill(0);
  for(const {name,group,size,free} of moves){
   const p=group.position;
   if(free||Math.abs(p.x-hub.x)>8.6||Math.abs(p.z-hub.y)>5.2)continue;
   const q=group.quaternion;
   half.copy(size).multiplyScalar(.5);
   box.min.copy(half).negate();box.max.copy(half);group.updateMatrix();box.applyMatrix4(group.matrix);
   const y=box.min.y;
   if(y<.39||y>1.61)continue;
   const layer=y<1?0:y<1.24?1:y<1.375?2:3;
   const start=[.48,1.15,1.30,1.40][layer];
   const lift=Math.max(y-start,0),attn=Math.max(0,1-lift*(layer===0?3:4.2));
   if(attn===0)continue;
   let ux=1-2*(q.y*q.y+q.z*q.z),uz=2*(q.x*q.z-q.y*q.w);
   const norm=Math.hypot(ux,uz);if(norm<.001)continue;
   ux/=norm;uz/=norm;
   let a=half.x,b=half.z;
   if(Math.abs(q.x)+Math.abs(q.z)>.17){a=(box.max.x-box.min.x)/2;b=(box.max.z-box.min.z)/2;ux=1;uz=0}
   const air=layer?.02:.18,spread=lift*.6+air;
   footprint(p.x,p.z,a*1.55+spread,b*1.65+spread,layer,(layer?.37:.46)*attn,ux,uz);
   const desk=/Desk|OfferingTable|FlowerStand|EmbroideryBench|Silk_frame/.test(name);
   if(desk){
    for(const u of [-1,1])for(const v of [-1,1]){
     const dx=u*(a-.095),dz=v*(b-.083);
     footprint(p.x+ux*dx-uz*dz,p.z+uz*dx+ux*dz,.155+lift,.155+lift,layer,.51*attn)
    }
   }else if(!/Handscroll|Mirror|PlumScreen|PlumBoughs/.test(name)){
    footprint(p.x,p.z,a*1.09+.015,b*1.09+.015,layer,.51*attn,ux,uz);
   }
  }
  map.needsUpdate=true
 }
 function patch(s){
  s.uniforms.roomCentre={value:hub};s.uniforms.roomOcclusion={value:map};
  s.vertexShader='varying vec3 roomPoint;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nroomPoint=(modelMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader='varying vec3 roomPoint; uniform vec3 roomCentre; uniform sampler2D roomOcclusion;\n'+s.fragmentShader.replace('#include <aomap_fragment>',`
   #include <aomap_fragment>
   vec2 d=roomPoint.xz-roomCentre.xy;
   float inside=roomCentre.z*(1.-smoothstep(6.2,7.95,abs(d.x)))*(1.-smoothstep(3.32,4.95,abs(d.y)))*(1.-smoothstep(3.,4.,roomPoint.y));
   if(inside>.001){
    // Darker at the rear of a room. Direct sunlight and lacquer highlights stay separate.
    float shade=inside*(.17+.35*(1.-smoothstep(-3.35,3.55,d.y)));
    reflectedLight.indirectDiffuse*=1.-shade*vec3(.95,1.,1.06);
    reflectedLight.indirectSpecular*=1.-shade*.65;
    vec4 bands=texture2D(roomOcclusion,d/vec2(16.,10.)+.5);
    float y=roomPoint.y;
    vec4 fade=1.-smoothstep(vec4(.014,.009,.012,.018),vec4(.25,.084,.083,.124),abs(vec4(y)-vec4(.48,1.159,1.304,1.414)));
    float up=clamp(dot(normal,viewMatrix[1].xyz),0.,1.);
    float occ=clamp(dot(fade,bands)*inside*(.27+.73*up),0.,.75);
    reflectedLight.indirectDiffuse*=1.-occ;
    reflectedLight.indirectSpecular*=1.-occ*.84;
    reflectedLight.directDiffuse*=1.-occ*.36;
   }
  `);
 }
 return {update,patch}
}

