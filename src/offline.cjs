const fs=require('fs'),path=require('path'),esbuild=require('esbuild');
process.chdir(__dirname);
const out=path.resolve('../HanPalace-offline.html');
const files=['scroll.jpg','palace.bin.gz','palace.json',...['maps','views'].flatMap(dir=>fs.readdirSync('../'+dir).filter(s=>/\.(jpg|hdr)$/.test(s)).map(s=>dir+'/'+s))];
let source=fs.readFileSync('main.js','utf8')
 .replace('await fetch(url)','await fetch(window.localAsset(url))')
 .replace("tl.loadAsync('maps/'+D.textures[i]+(n?'_nor_gl.jpg':'_Diffuse.jpg')+q)","tl.loadAsync(window.localAsset('maps/'+D.textures[i]+(n?'_nor_gl.jpg':'_Diffuse.jpg')))")
 .replace("loadAsync('maps/kloofendal_48d_partly_cloudy_puresky.hdr'+q)","loadAsync(window.localAsset('maps/kloofendal_48d_partly_cloudy_puresky.hdr'))")
 .replace(".src='views/'+i+'.jpg'",".src=window.localAsset('views/'+i+'.jpg')");
const js=esbuild.buildSync({stdin:{contents:source,resolveDir:process.cwd()},bundle:true,write:false,minify:true,legalComments:'inline'}).outputFiles[0].text;
const html=fs.readFileSync('../index.html','utf8').replaceAll('src="scroll.jpg"','data-local="scroll.jpg"').split('<script defer src="./app.js')[0];
const fd=fs.openSync(out,'w');const write=s=>fs.writeFileSync(fd,s);
write(html);
for(const f of files)write('<script type="application/octet-stream" id="data-'+f+'">'+fs.readFileSync('../'+f).toString('base64')+'</script>\n');
write('<script>\n'+String(function init(){
 const loaded=new Map();
 window.localAsset=function(url){
  const file=url.split('?')[0];
  if(!loaded.has(file)){
   const data=document.getElementById('data-'+file);
   if(!data)throw Error('Missing packaged asset '+file);
   const source=atob(data.textContent),arr=new Uint8Array(source.length);
   for(let i=0;i<arr.length;i++)arr[i]=source.charCodeAt(i);
   const type=file.endsWith('.jpg')?'image/jpeg':file.endsWith('.json')?'application/json':'application/octet-stream';
   loaded.set(file,URL.createObjectURL(new Blob([arr],{type})));data.remove()
  }
  return loaded.get(file)
 };
 for(const el of document.querySelectorAll('[data-local]'))el.src=window.localAsset(el.dataset.local);
})+'\ninit();\n</script>\n<script>\n'+js+'\n</script>\n');
for(const name of ['three-LICENSE.txt','cannon-es-LICENSE.txt'])write('<script type="text/plain">'+fs.readFileSync('../src/'+name,'utf8')+'</script>');
write('</body></html>');fs.closeSync(fd);
console.log('offline package',files.length,fs.statSync(out).size);
