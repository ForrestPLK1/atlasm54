const fs=require('node:fs'),assert=require('node:assert/strict');
const cp=require('node:child_process'),path=require('node:path');
process.chdir(path.resolve(__dirname,'../..'));
const before=process.env.CAD_BASELINE?fs.readFileSync(process.env.CAD_BASELINE,'utf8'):cp.execFileSync('git',['show','199f6db789097915c02b1250841a71ae61dc2c56:index.html'],{encoding:'utf8',maxBuffer:4<<20});
const after=fs.readFileSync('index.html','utf8');
(async()=>{
const getScript=s=>s.match(/<script>([\s\S]*?)<\/script>/)[1];
const syncScript=s=>getScript(s).replace("(async()=>{","(()=>{").replace(/await (?:globalThis\.ATLAS_CAD_READY|Promise\.all\(\[[^\]]+\]\));/,'');
const original=syncScript(before),current=syncScript(after);
new Function(current);
const added={skorupa:'skorupa',belka:'belka'};
const changed={...added,icv:'icv',airbox:'airbox',klapafil:'klapafil',wkladpow:'wkladpow',kanal:'kanal',maf:'maf',guma:'guma'};
async function loadFiles(html,baseline=false){
 for(const m of html.matchAll(/<script src="([^"]+)"><\/script>/g)){
  const content=baseline?(process.env.CAD_BASELINE?fs.readFileSync(path.join(path.dirname(process.env.CAD_BASELINE),m[1]),'utf8'):cp.execFileSync('git',['show','199f6db789097915c02b1250841a71ae61dc2c56:'+m[1]],{encoding:'utf8',maxBuffer:16<<20})):fs.readFileSync(m[1],'utf8');
  new Function(content)();
 }
 await Promise.all(Object.keys(globalThis).filter(k=>k.startsWith('ATLAS_')&&k.endsWith('_READY')).map(k=>globalThis[k]));
}
await loadFiles(before,true);
const beforeGeom=new Function("return "+original.slice(0,original.indexOf("const root=")).trimStart()+"return {pieces};})()")();
await loadFiles(after);
const newAssets={};
for(const name of Object.values(changed)){
 const d=globalThis['ATLAS_CAD_'+name.toUpperCase()];
 assert.ok(d?.positionOrigin?.length===3,name+' missing origin');
 newAssets[name]=d;
}
let gpuBuffers=0,gpuDrawCalls=0,gpuDeletes=0,blits=0,gpuError=0;
const gl={
 VERTEX_SHADER:1,FRAGMENT_SHADER:2,COMPILE_STATUS:3,LINK_STATUS:4,ARRAY_BUFFER:5,ELEMENT_ARRAY_BUFFER:6,FLOAT:7,UNSIGNED_BYTE:8,UNSIGNED_INT:9,STATIC_DRAW:10,NO_ERROR:0,DEPTH_TEST:11,LEQUAL:12,CULL_FACE:13,BLEND:14,COLOR_BUFFER_BIT:16,DEPTH_BUFFER_BIT:32,TRIANGLES:33,
 createShader:()=>({}),shaderSource(){},compileShader(){},getShaderParameter:()=>true,deleteShader(){},createProgram:()=>({}),attachShader(){},linkProgram(){},getProgramParameter:()=>true,getUniformLocation:()=>({}),isContextLost:()=>false,createVertexArray:()=>({}),bindVertexArray(){},deleteVertexArray(){},
 createBuffer(){gpuBuffers++;return {}},bindBuffer(){},bufferData(t,data){assert.ok(data.length>0)},enableVertexAttribArray(){},vertexAttribPointer(){},deleteBuffer(){gpuDeletes++},getError:()=>gpuError,
 DITHER:50,FRAMEBUFFER:51,TEXTURE_2D:52,RENDERBUFFER:53,FRAMEBUFFER_COMPLETE:54,RGBA8:55,RGBA:56,DEPTH_COMPONENT24:57,
 createFramebuffer:()=>({}),createTexture:()=>({}),createRenderbuffer:()=>({}),bindFramebuffer(){},bindTexture(){},texParameteri(){},texImage2D(){},framebufferTexture2D(){},bindRenderbuffer(){},renderbufferStorage(){},framebufferRenderbuffer(){},checkFramebufferStatus:()=>54,deleteFramebuffer(){},deleteTexture(){},deleteRenderbuffer(){},readPixels(x,y,w,h,f,t,d){d.fill(0)},disableVertexAttribArray(){},vertexAttrib3f(){},uniform4f(l,...v){assert.equal(v.length,4);assert.ok(v.every(Number.isFinite))},
 viewport(){},clearColor(){},clearDepth(){},enable(){},depthFunc(){},disable(){},clear(){},useProgram(){},uniformMatrix3fv(l,t,x){assert.equal(x.length,9);assert.ok(x.every(Number.isFinite))},uniform3f(l,x,y,z){assert.ok([x,y,z].every(Number.isFinite))},uniform1f(){},
 drawElements(mode,count,type){assert.ok(count>0);assert.equal(type,this.UNSIGNED_INT);gpuDrawCalls++},flush(){}
};
class E{
 constructor(tag='div',id=''){this.tagName=tag.toUpperCase();this.id=id;this.children=[];this._value='';this.hidden=false;this.disabled=false;this.textContent='';this.dataset={};this.style={};this.attributes={};this.classList={add(){},remove(){}};this.events={}}
 appendChild(child){this.children.push(child);return child}
 replaceChildren(...child){this.children=child}
 get options(){return this.children.flatMap(e=>e.tagName==='OPTION'?[e]:e.options)}
 get value(){return this._value}
 set value(v){this._value=this.tagName==='SELECT'&&!this.options.some(o=>o.value===String(v))?'':String(v)}
 setAttribute(name,value){this.attributes[name]=String(value)}
 addEventListener(name,fn){this.events[name]=fn}
 getContext(kind){return kind==="webgl2"?gl:{clearRect(){},drawImage(){blits++}}}
}
const markup=after.slice(0,after.indexOf('<script>')),elements={};
for(const m of markup.matchAll(/<([a-z][a-z0-9]*)\b[^>]*\bid="([^"]+)"[^>]*>/gi))elements[m[2]]=new E(m[1],m[2]);
for(const id of ['m-view','m-part']){
 const rx=new RegExp('<select[^>]*id="'+id+'"[^>]*>([\\s\\S]*?)<\\/select>'),match=markup.match(rx);
 for(const m of match[1].matchAll(/<option value="([^"]*)">([^<]+)<\/option>/g)){const opt=new E('option');opt.value=m[1];opt.textContent=m[2];elements[id].appendChild(opt)}
}
const root=elements['atlas-m54'];root.querySelector=sel=>elements[sel.slice(1)];
const document={getElementById:id=>elements[id],createElement:tag=>new E(tag)};
const window={};
const requestAnimationFrame=()=>1,cancelAnimationFrame=()=>{};
class FakeWorker{
 static instances=[];
 constructor(url){this.url=url;this.terminated=false;FakeWorker.instances.push(this)}
 postMessage(m){this.sent=m}
 terminate(){this.terminated=true}
 receive(data){this.onmessage({data})}
}
const source=current.replace('paint();sync();draw();','sync();return {state,pieces,byKey,hp,shown,raster,mode,choose,selectDev,drawHighGPU,releaseHighGPU,getPixels:()=>pixels,getFrame:()=>frame, drawSceneGPU, gpuSceneProjection, getSceneGPU:()=>sceneGPU, hit};');
const a=new Function('document','window','requestAnimationFrame','cancelAnimationFrame','Worker','return '+source.trimStart())(document,window,requestAnimationFrame,cancelAnimationFrame,FakeWorker);
assert.equal(beforeGeom.pieces.length,111);
assert.equal(a.pieces.length,113);
assert.ok(a.byKey.blok.cad);
assert.equal(a.byKey.blok.mat.length,globalThis.ATLAS_CAD_BLOCK.triangleCount);
assert.ok(a.byKey.glowica.cad);
assert.equal(a.byKey.glowica.mat.length,globalThis.ATLAS_CAD_HEAD.triangleCount);
assert.equal(a.byKey.glowica.lod,undefined);
let beforeTotal=0,afterTotal=0;
for (let old of beforeGeom.pieces) {
 let next=a.byKey[old.key];assert.ok(next,old.key);
 for(let k of ['key','name','id','grp','dir','cy'])assert.deepEqual(next[k],old[k],old.key+' '+k);
 beforeTotal+=old.mat.length;afterTotal+=next.mat.length;
 assert.equal(next.tri.length,3*next.mat.length);assert.ok(next.xyz.every(Number.isFinite));
 assert.ok(next.tri.every(i=>i<next.xyz.length/3),old.key+' invalid index');
 if(next.normal){assert.equal(next.normal.length,next.xyz.length);assert.ok(next.normal.every(Number.isFinite));}
 for(let k of ['xyz','tri','mat','normal'])assert.deepEqual(next[k],old[k],old.key+' '+k);
}
for (const [key,name] of Object.entries(changed)){
 const p=a.byKey[key],d=newAssets[name];
 assert.ok(p.cad);assert.equal(p.mat.length,d.triangleCount);
 assert.equal(p.cadPath,'assets/M54B30-'+name+'.step.zip');
 assert.ok(p.xyz.every((v,i)=>v===Math.fround(d.xyz[i]*d.positionScale+d.positionOrigin[i%3])));
 const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];
 for(let i=0;i<p.xyz.length;i++){lo[i%3]=Math.min(lo[i%3],p.xyz[i]);hi[i%3]=Math.max(hi[i%3],p.xyz[i]);}
 if(Object.hasOwn(added,key)){
    const dz=hi[2]-lo[2];
    assert.ok(key==='skorupa'?dz>4100&&dz<4400:dz>150&&dz<300);
    assert.ok(p.tri.every(i=>i<p.xyz.length/3));
    assert.ok(p.normal.every(Number.isFinite));
    afterTotal+=p.mat.length;
 }else assert.ok(lo.every((v,i)=>hi[i]-v>1&&hi[i]-v<700));
 console.log('PASS '+key+' origin-aware position decoding, '+d.triangleCount+' triangles, bounds '+lo+' / '+hi);
}
console.log('PASS 111 untouched parts, 113 total. Triangles '+beforeTotal+' -> '+afterTotal);
if(process.env.CAD_REVIEW_DIR){
 fs.mkdirSync(process.env.CAD_REVIEW_DIR,{recursive:true});
 for(const key of ['blok','glowica','dekiel','uszcz','lancuch','vanos','termo','pokrywa','pompa','kanal','airbox','wkladpow','klapafil','maf','guma','przep','icv','disa','dolot','oslona','oslonalistwy','korek','zbwsp','pokfil','bagnet','zbiornik','chlodnica','tunel','pasprzod','sprysk','kielichy','podszybie','mikroklapa','wneki','gorny','went','filtr','bplus','ebox','sap','servo','zbham','pas','alt','kolo','ac','wsp','dolny']){
  const p=a.byKey[key],enc=v=>Buffer.from(v.buffer,v.byteOffset,v.byteLength).toString('base64');
  fs.writeFileSync(path.join(process.env.CAD_REVIEW_DIR,key+'.json'),JSON.stringify({xyz:enc(p.xyz),normal:enc(p.normal||new Float32Array(p.xyz.length)),tri:enc(p.tri),mat:enc(p.mat)}))
 }
}
const el=id=>elements['m-'+id];
function validate(expected){
 assert.equal(a.state.view,'dev');assert.equal(a.state.solo,true);
 assert.equal(a.state.sel,expected);assert.deepEqual(a.pieces.filter(a.shown).map(p=>p.key),[expected]);
 assert.equal(el('name').textContent,a.byKey[expected].name);assert.match(el('dev-meta').textContent,new RegExp('ID: '+expected+' '));
}
assert.equal(el('dev-tools').hidden,true);
el('dev').onclick();validate('blok');assert.equal(el('dev-tools').hidden,false);assert.equal(el('part').options.length,114);
let unique=0;
for(const p of a.pieces){
 el('part').value=p.key;el('part').onchange();validate(p.key);
 a.raster(180,140,false,false);assert.deepEqual(a.getFrame().map(p=>p.key),[p.key]);assert.ok(a.getPixels().some((x,i)=>i%4===3&&x>0),'Empty render for '+p.key);
 unique++;
}
el('dev-search').value='termostat';el('dev-search').oninput();const filtered=el('part').options.filter(o=>o.value);assert.ok(filtered.length>0&&filtered.length<111);
el('dev-search').onkeydown({key:'Enter',preventDefault(){}});validate(filtered[0].value);
el('dev-next').onclick();validate(filtered[filtered.length>1?1:0].value);
el('dev-prev').onclick();validate(filtered[0].value);
el('dev-search').value='lozysk';el('dev-search').oninput();assert.ok(el('part').options.some(o=>o.value==='podpory'),'Polish folding');
el('dev-search').value='xxxxxxxxxx_no_result';el('dev-search').oninput();assert.equal(el('part').options.length,1);assert.equal(el('dev-prev').disabled,true);assert.equal(el('dev-next').disabled,true);
a.choose('wal',true);validate('wal');assert.equal(el('dev-search').value,'');assert.equal(el('part').options.length,114);
a.state.zoom=2;el('fit').onclick();assert.equal(a.state.zoom,1);validate('wal');
el('dev').onclick();assert.equal(a.state.view,'bay');assert.equal(a.state.solo,false);assert.equal(el('dev-tools').hidden,true);assert.equal(el('part').options.length,114);
el('view').value='dev';el('view').onchange();validate('wal');
root.events.keydown({key:'Escape'});assert.equal(a.state.view,'bay');assert.equal(a.state.solo,false);assert.equal(el('dev-tools').hidden,true);
a.mode('head');assert.deepEqual(a.pieces.filter(a.shown).map(p=>p.key).sort(),['glowica','loze_dolot','loze_wydech']);
a.mode('bearings');assert.equal(a.pieces.filter(a.shown).length,6);
a.mode('model');el('part').value='termo';el('part').onchange();assert.equal(a.state.sel,'termo');assert.equal(a.state.solo,false);
el('solo').onclick();assert.equal(a.state.solo,true);assert.deepEqual(a.pieces.filter(a.shown).map(p=>p.key),['termo']);
el('solo').onclick();assert.equal(a.state.solo,false);
console.log('PASS syntax; geometry verified separately; '+unique+'/113 individually rendered; filtering, Polish search, prev/next, empty search, related selection, camera reset, DEV button and dropdown, Escape, bearing view, original isolation.');
// DEV lifecycle: off by default, select supported, progress, stale job rejection,
 // success, disable, exit and resume. Actual worker mesh is tested separately.
 a.mode('dev');a.selectDev('glowica');
 assert.equal(el('high-poly').disabled,true);assert.equal(a.hp.enabled,false);
 assert.equal(el('cad-download').hidden,false);assert.equal(el('cad-download').href,'assets/M54B30-head.step.zip');
 assert.match(el('high-status').textContent,/0,015 mm/);
 for(const [key,name] of Object.entries(changed)){
  a.selectDev(key);assert.equal(el('high-poly').disabled,true);assert.equal(el('cad-download').hidden,false);
  assert.equal(el('cad-download').href,'assets/M54B30-'+name+'.step.zip');
  assert.match(el('high-status').textContent,/CAD B-Rep/);
 }
 a.selectDev('loze_wydech');assert.equal(el('high-poly').disabled,false);
 el('high-poly').onclick();assert.equal(a.hp.enabled,true);let job=FakeWorker.instances.at(-1);assert.equal(job.sent.key,'loze_wydech');
 job.receive({type:'progress',key:'loze_wydech',progress:.52});assert.match(el('high-status').textContent,/52%/);
 a.selectDev('loze_dolot');assert.ok(job.terminated);let job2=FakeWorker.instances.at(-1);assert.equal(job2.sent.key,'loze_dolot');
 job.receive({type:'done',key:'loze_wydech',...a.byKey.loze_wydech});assert.equal(a.hp.mesh,null);
 let mesh=a.byKey.loze_dolot;job2.receive({type:'done',key:'loze_dolot',xyz:mesh.xyz,tri:mesh.tri,mat:mesh.mat,normal:mesh.normal});assert.ok(a.hp.mesh);assert.ok(job2.terminated);
 assert.match(el('high-status').textContent,/pełna siatka/);
 const cachedMesh=a.hp.mesh,workerCount=FakeWorker.instances.length;el('high-poly').onclick();assert.equal(a.hp.enabled,false);assert.equal(a.hp.mesh,cachedMesh);el('high-poly').onclick();assert.equal(a.hp.enabled,true);assert.equal(a.hp.mesh,cachedMesh);assert.equal(FakeWorker.instances.length,workerCount);
 a.selectDev('glowica');assert.ok(el('high-poly').disabled);assert.equal(a.hp.mesh,null);
 a.selectDev('loze_wydech');let job3=FakeWorker.instances.at(-1);assert.ok(!job3.terminated);a.mode('model');assert.ok(job3.terminated);assert.equal(a.hp.mesh,null);
 a.mode('dev');a.selectDev('loze_wydech');let job4=FakeWorker.instances.at(-1);el('high-poly').onclick();assert.ok(job4.terminated);assert.equal(a.hp.enabled,false);
 console.log('PASS High Poly button, progress, stale messages, cancellation on selection and exit, ordinary geometry unaffected.');

// Invoke actual JS WebGL routing with a mock API; real shaders and large mesh
 // separately rendered using EGL/GLES. Verify allocation/cache and fallback.
 const p=a.byKey.loze_dolot;const gpuMesh={xyz:p.xyz,normal:p.normal,tri:p.tri,mat:p.mat,vertexMat:new Uint8Array(p.xyz.length/3)};
 a.mode('dev');a.selectDev('loze_dolot');
 a.hp.enabled=true;a.hp.key='loze_dolot';a.hp.mesh=gpuMesh;a.hp.gpuFailed=false;
 assert.equal(a.drawHighGPU(p,gpuMesh,1400,800),true);assert.equal(gpuBuffers,4);assert.equal(gpuDrawCalls,1);assert.equal(blits,1);
 assert.equal(a.drawHighGPU(p,gpuMesh,700,400),true);assert.equal(gpuBuffers,4);assert.equal(gpuDrawCalls,2);
 a.releaseHighGPU();assert.equal(gpuDeletes,4);
 gpuError=1;assert.equal(a.drawHighGPU(p,gpuMesh,1400,800),false);assert.equal(a.hp.gpuFailed,true);assert.equal(gpuDeletes,8);console.log('PASS GPU upload, buffer caching, drawing, blit, disposal, error fallback.');

gpuError=0;
a.hp.enabled=false;a.mode('dev');a.selectDev('blok');
assert.equal(el('cad-download').hidden,false);assert.match(el('high-status').textContent,/CAD B-Rep/);
assert.ok(a.drawSceneGPU(1100,700,false));
let b=gpuBuffers,d=gpuDrawCalls;
assert.ok(a.drawSceneGPU(700,400,true));assert.equal(gpuBuffers,b);assert.ok(gpuDrawCalls>d);
a.selectDev('glowica');assert.equal(el('cad-download').href,'assets/M54B30-head.step.zip');assert.ok(a.drawSceneGPU(1100,700,false));
for(const key of ['dekiel','dolot']){a.selectDev(key);assert.ok(a.drawSceneGPU(1100,700,false));}
a.mode('bay');assert.ok(a.drawSceneGPU(800,500,false));
assert.ok(!a.shown(a.byKey.skorupa)&&!a.shown(a.byKey.belka));
el('e46').onclick();
assert.equal(a.state.view,'e46');
for(const k of ['skorupa','belka','lapy','blok','miska','airbox'])assert.ok(a.shown(a.byKey[k]),k);
for(const k of ['kielichy','podszybie','wneki','dolna'])assert.ok(!a.shown(a.byKey[k]),k);
assert.ok(a.drawSceneGPU(800,500,false));
function renderBody(view){
 assert.equal(a.state.view,view);
 a.raster(1000,620,false,false);
 const pixels=a.getPixels();
 let coverage=0;
 for(let i=3;i<pixels.length;i+=4)if(pixels[i])coverage++;
 assert.ok(coverage>24000&&coverage<500000,view+' coverage '+coverage);
 if(process.env.ATLAS_RGBA_DIR)fs.writeFileSync(path.join(process.env.ATLAS_RGBA_DIR,view+'.rgba'),pixels);
}
renderBody('e46');
el('e46').onclick();
renderBody('shell');
assert.deepEqual(a.pieces.filter(a.shown).map(p=>p.key),['skorupa']);
assert.ok(a.drawSceneGPU(800,500,false));
a.mode('bay');a.choose('belka',true);assert.ok(a.shown(a.byKey.belka));
console.log('PASS E46 shell, mounted M54 and original bay isolation');
a.mode('bearings');assert.ok(a.drawSceneGPU(800,500,false));
a.mode('cycle');assert.ok(a.drawSceneGPU(800,500,true));
a.mode('dev');a.selectDev('termo');assert.equal(el('cad-download').hidden,true);assert.ok(a.drawSceneGPU(800,500,false));
gpuError=1;assert.equal(a.drawSceneGPU(800,500,false),false);a.raster(800,500,false,false);
console.log('PASS CAD GPU, cache, bay, bearings, cycle, DEV selection, CPU fallback');

})().catch(e=>{console.error(e);process.exitCode=1});
