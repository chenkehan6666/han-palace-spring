// Original ornamental materials. From the workbook root, run node src/craft/patterns.cjs maps.
const {createCanvas}=require('@napi-rs/canvas'),fs=require('fs'),path=require('path');
const out=process.argv[2]||'repo/maps';
let seed=731348;
const rnd=()=>((seed=Math.imul(seed,1664525)+1013904223|0)>>>0)/4294967296;
const {PI,sin,cos,abs,pow}=Math,tau=2*PI;
let W,H,c,g;
function begin(w,h,color){
 W=w;H=h;c=createCanvas(w,h);g=c.getContext('2d');g.fillStyle=color;g.fillRect(0,0,W,H);g.lineCap=g.lineJoin='round'
}
const ink='#4f3028',flax='#e6c486',gold='#c19557',mint='#7cab9a',petal='#b35545',clay='#cc8252',deep='#354444';
function locate(x,y,a,k,f){g.save();g.translate(x,y);g.rotate(a);g.scale(k,k);f();g.restore()}
function ellipse(x,y,a,b,fill,stroke,width=1,r=0){g.beginPath();g.ellipse(x,y,a,b,r,0,tau);finish(fill,stroke,width)}
function finish(f,s,w=1){if(f){g.fillStyle=f;g.fill()}if(s){g.lineWidth=w;g.strokeStyle=s;g.stroke()}}
function line(x,y,u,v,col,w=1){g.beginPath();g.moveTo(x,y);g.lineTo(u,v);finish(null,col,w)}
function band(y,w,hue){g.strokeStyle=hue;g.lineWidth=w;g.strokeRect(y,y,W-2*y,H-2*y)}
function lotus(x,y,r,a=0,clr=petal){
 locate(x,y,a,r/60,()=>{
 for(let j=0;j<3;j++)for(let i=0;i<8;i++)locate(0,0,(i+.5*j)*tau/8,[1,.72,.46][j],()=>{
 g.beginPath();g.moveTo(0,-12);g.bezierCurveTo(-10,-14,-25,-48,-10,-51);g.quadraticCurveTo(-3,-51,0,-60);g.quadraticCurveTo(3,-51,10,-51);g.bezierCurveTo(25,-48,10,-14,0,-12);
 finish([clr,flax,clay][j],ink,1.65);
 for(let x=-1;x<=1;x++)line(0,-22,x*7,-46,[flax,petal,flax][j],1.5);
 });
 ellipse(0,0,10,10,ink,gold,2.5);
 for(let i=0;i<7;i++)ellipse(6*cos(i*tau/7),6*sin(i*tau/7),1.9,1.9,flax);
 })
}
function fern(x,y,a,sz,col){
 locate(x,y,a,sz/78,()=>{
  g.beginPath();g.moveTo(0,0);g.bezierCurveTo(-14,2,-20,-8,-23,-16);g.quadraticCurveTo(-9,-12,-16,-29);
  g.quadraticCurveTo(-22,-43,-12,-52);g.bezierCurveTo(-16,-62,-3,-75,6,-78);
  g.quadraticCurveTo(4,-64,12,-56);g.quadraticCurveTo(18,-49,11,-36);g.quadraticCurveTo(13,-26,22,-30);
  g.quadraticCurveTo(23,-10,0,0);finish(col,ink,1.4);
  g.beginPath();g.moveTo(0,3);g.quadraticCurveTo(-9,-34,3,-70);finish(null,flax,1.6);
  for(let i=0;i<5;i++)for(let s of [-1,1])line(-3,-i*10-6,-3+(12-i)*s,-i*10-17,flax,1)
 });
}
function knot(x,y,r){
 locate(x,y,0,r/100,()=>{
 for(let i=0;i<8;i++)locate(0,0,i*tau/8,1,()=>{
  for(let j=0;j<3;j++){
   g.beginPath();g.moveTo(-38,-92);g.bezierCurveTo(-16,-91,-19,-109,0,-117);g.bezierCurveTo(19,-109,16,-91,38,-92);finish(null,[ink,flax,petal][j],[12,9,4][j]);
  }
  fern(0,-48,.46,46,mint);fern(0,-48,-.46,46,mint);
  ellipse(0,-92,5.8,11,clay,flax,1.8)
 });
 lotus(0,0,63,.1)
 })
}
function vines(x,y,n,a,l){
 locate(x,y,a,1,()=>{
  for(let i=0;i<n;i++)locate(i*l,0,0,l/96,()=>{
   for(let s of [-1,1]){
    g.beginPath();g.moveTo(0,0);g.bezierCurveTo(31,0,48,-s*33,76,-s*4);g.quadraticCurveTo(88,2,96,0);finish(null,flax,2.5);
    fern(30,8*s,s===1?1.82:1.32,33,mint);
   }
   lotus(0,0,23,i*.88,i%2?clay:petal)
  });lotus(n*l,0,24)
 })
}
function texture(name,grain,strength){
 const img=g.getImageData(0,0,W,H),data=img.data,normal=g.createImageData(W,H),px=normal.data;
 let heights=new Float32Array(W*H);
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  let k=y*W+x,i=k*4,t=sin(2.096*y+sin(2.087*x+.1*sin(y/22)))+cos(1.57*x+.65*cos(y*2.3));
  let v=(rnd()-.5)*grain+t*grain*.252+3.2*sin(y*.013)*cos(x*.053)+1.6*sin(y*.42+cos(x*.02));
  heights[k]=(data[i]+data[i+1]+data[i+2])/3+v*1.6;
  for(let j=0;j<3;j++)data[i+j]+=v;
 }
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  let k=y*W+x,i=k*4;
  let dx=(heights[y*W+(x+1)%W]-heights[y*W+(x+W-1)%W])*strength,dy=(heights[((y+1)%H)*W+x]-heights[((y+H-1)%H)*W+x])*strength;
  let q=126/Math.sqrt(dx*dx+dy*dy+1);
  px[i]=128-dx*q;px[i+1]=128+dy*q;px[i+2]=128+q;px[i+3]=255;
 }
 g.putImageData(img,0,0);fs.writeFileSync(path.join(out,name+'_Diffuse.jpg'),c.toBuffer('image/jpeg',.92*100));
 g.putImageData(normal,0,0);fs.writeFileSync(path.join(out,name+'_nor_gl.jpg'),c.toBuffer('image/jpeg',84))
}
function carpet(){
 begin(1280,1024,'#243f48');
 for(let y=0;y<10;y++)for(let x=0;x<13;x++){
  let xx=110*x+(y%2)*55,yy=y*104;
  g.save();g.globalAlpha=.55;
  for(let a=0;a<4;a++)fern(xx,yy,a*PI/2+.7,41,'#48766b');
  lotus(xx,yy,13+x%3,.25,clay);g.restore()
 }
 for(let [m,w,c] of [[60,114,ink],[59,104,flax],[59,98,petal],[59,91,ink],[59,83,deep],[59,77,clay],[59,71,'#743933'],[59,63,'#5a312f'],[114,9,gold],[120,3,flax],[133,2,flax]])band(m,w,c);
 vines(61,60,13,0,(W-122)/13);vines(61,H-60,13,0,(W-122)/13);vines(60,61,10,PI/2,(H-122)/10);vines(W-60,61,10,PI/2,(H-122)/10);
 for(let x of [0,1])for(let y of [0,1]){
  let u=x?W-159:159,v=y?H-159:159;
  knot(u,v,49);
  for(let j=1;j<=4;j++){let k=245-j*11;fern(u+(1-2*x)*j*32,v,(1-2*x)*(y?.66:2.46),k*.36,mint);fern(u,v+(1-2*y)*j*32,(1-2*x)*(y?.94:2.2),k*.36,mint)}
 }
 for(let j=0;j<12;j++)locate(W*.5,H*.5,tau*j/12,1,()=>{
  fern(0,-160,.84,111,mint);fern(0,-160,-.84,111,mint);lotus(0,-246,25,0,petal)
 });
 knot(W/2,H/2,157);knot(267,H/2,64);knot(W-267,H/2,64);
 texture('lotus_tapestry',32,.0032)
}
function damask(){
 begin(576,576,'#9e917d');
 for(let x=-1;x<=4;x++)for(let y=-1;y<=8;y++){
 let u=144*x+y%2*72,v=y*72;
 g.save();g.globalAlpha=.46;
 for(let t=0;t<4;t++)fern(u,v,PI*t/2+.47,49,'#b6a792');
 lotus(u,v,28,0,'#a9895e');g.restore()
 }texture('cloud_damask',22,.0035)
}
function landscape(){
 begin(1728,920,'#e4d4b3');
 function edge(x,z,scale){return (sin(x*.006+z)*.51+sin(x*.013+z*2)*.19+sin(x*.024+z*1.6)*.11+.061*sin(x*.063+z)+.025*cos(x*.124)+.012*sin(x*.331))*scale}
 function tree(x,y,l,w,a,d){
  let u=x+sin(a)*l,v=y-cos(a)*l;line(x,y,u,v,'#36423c',w);
  if(d>0)for(let j=0;j<2;j++)tree(u,v,l*(.53+rnd()*.24),w*.64,a*.53+(j-.5)*(.95+rnd()*.75),d-1);
  else for(let j=0;j<26;j++)ellipse(u+(rnd()-.5)*l*3,v-rnd()*l*.6,l*(.19+rnd()*.3),.35+rnd()*1.3,rnd()>.3?'#364942':'#707653')
 }
 for(let z=0;z<6;z++){
  const base=260+z*92,scale=[208,222,180,116,159,127][z],hue=['#adad99','#84948b','#687f78','#537774','#4b635d','#3f5550'][z];
  let yy=x=>base+edge(x,z*2.53,scale),wash=g.createLinearGradient(0,base-100,0,base+127);
  wash.addColorStop(0,hue);wash.addColorStop(1,'#e1d4b8');
  g.beginPath();g.moveTo(0,base+205);
  for(let i=0;i<=W;i++)g.lineTo(i,yy(i)+(rnd()-.5)*3);
  g.lineTo(W,base+205);g.closePath();g.globalAlpha=.91;finish(wash);
  for(let j=0;j<2100;j++){
   let x=rnd()*W,y=yy(x),w=rnd()*29;
   g.globalAlpha=rnd()*.148;g.beginPath();g.moveTo(x,y);
   for(let k=0;k<13;k++){x+=w*.1+4*(rnd()-.5);y+=rnd()*8;g.lineTo(x,y)}
   finish(null,hue,1+rnd()*3)
  }
  if(z>1)for(let k=0;k<11;k++){
    let x=rnd()*W;
    for(let i=0;i<7;i++){
     let u=x+rnd()*84;g.globalAlpha=.14+rnd()*.46;
     tree(u,yy(u)+5,5+rnd()*z*3,.44+z*.16,(rnd()-.5)*.56,2)
    }
  }
  g.globalAlpha=1
 }
 g.globalAlpha=.67;
 for(let i=0;i<26;i++){let u=rnd()*W;tree(u,810+22*rnd(),44+rnd()*52,4+rnd()*5,(rnd()-.5)*.62,4)}
 g.globalAlpha=1;
 for(let i=0;i<10;i++)line(0,830+i*9,W,832+i*9,'#b4af92',.55);
 band(10,13,'#6d7564');band(20,2,gold);
 texture('river_silk',15,.002)
}
carpet();damask();landscape()

