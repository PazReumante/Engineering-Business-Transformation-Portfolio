import http from 'node:http'; import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path';
import { createRequire } from 'node:module';
// puppeteer-core se resuelve desde el directorio de trabajo (donde se hizo npm i), no desde el repo.
const puppeteer=(await import(createRequire(process.cwd()+'/').resolve('puppeteer-core'))).default;
const ROOT=process.env.PYODIDE_DIR||process.argv[2];
const PAGE=`<!doctype html><meta charset=utf-8><script src="/pyodide.js"></script><script>
(async()=>{const t0=performance.now();const py=await loadPyodide({indexURL:'/'});const t1=performance.now();
const r=py.runPython('sum(range(10))');const t2=performance.now();
window.__res={loadMs:t1-t0,runMs:t2-t1,readyMs:t2-t0,result:r,heap:performance.memory?performance.memory.usedJSHeapSize:null,wasmMem:py._module.HEAPU8.length};})();
</script>`;
const mime={'.js':'text/javascript','.wasm':'application/wasm','.json':'application/json','.zip':'application/zip'};
const srv=http.createServer((q,s)=>{
 if(q.url==='/'||q.url.startsWith('/?')){s.writeHead(200,{'content-type':'text/html','cache-control':'no-store'});return s.end(PAGE);}
 const f=path.join(ROOT,q.url.split('?')[0]);if(!f.startsWith(ROOT)||!fs.existsSync(f)){s.writeHead(404);return s.end();}
 const ext=path.extname(f);let body=fs.readFileSync(f);const h={'content-type':mime[ext]||'application/octet-stream','cache-control':'public, max-age=31536000, immutable'};
 if(ext!=='.zip'&&(q.headers['accept-encoding']||'').includes('gzip')){body=zlib.gzipSync(body,{level:9});h['content-encoding']='gzip';}
 h['content-length']=body.length;s.writeHead(200,h);s.end(body);});
await new Promise(r=>srv.listen(0,'127.0.0.1',r));const port=srv.address().port;
const profiles={sin_throttling:null,'4G_rapida_9Mbps_170ms':{down:9e6/8,up:1.5e6/8,lat:170},'4G_lenta_1.6Mbps_150ms':{down:1.6e6/8,up:0.75e6/8,lat:150}};
const N=3;const out={};
const browser=await puppeteer.launch({executablePath:process.env.BROWSER_PATH,headless:true,args:['--no-sandbox']});
const version=await browser.version();
async function run(ctx,prof){const page=await ctx.newPage();const cdp=await page.createCDPSession();await cdp.send('Network.enable');
 if(prof)await cdp.send('Network.emulateNetworkConditions',{offline:false,downloadThroughput:prof.down,uploadThroughput:prof.up,latency:prof.lat});
 const files={};cdp.on('Network.responseReceived',e=>{files[e.requestId]={url:e.response.url.split('/').pop(),enc:e.response.headers['content-encoding']||'none',fromCache:e.response.fromDiskCache||e.response.fromPrefetchCache};});
 cdp.on('Network.loadingFinished',e=>{if(files[e.requestId])files[e.requestId].wire=e.encodedDataLength;});
 await page.goto(`http://127.0.0.1:${port}/`);await page.waitForFunction('window.__res',{timeout:300000});
 const res=await page.evaluate('window.__res');await page.close();
 const f=Object.values(files).filter(x=>x.url);const total=f.reduce((a,x)=>a+(x.wire||0),0);return {...res,transferredBytes:total,files:f};}
for(const [name,prof] of Object.entries(profiles)){out[name]={cold:[],warm:[]};
 for(let i=0;i<N;i++){const ctx=await browser.createBrowserContext();out[name].cold.push(await run(ctx,prof));out[name].warm.push(await run(ctx,prof));await ctx.close();}}
const med=a=>{const s=[...a].sort((x,y)=>x-y);return s[Math.floor(s.length/2)];};
const sum={browser:version,node:process.version,os:process.platform+' '+process.arch,N};
for(const [n,v] of Object.entries(out))sum[n]={cold_ready_ms:v.cold.map(x=>Math.round(x.readyMs)),cold_median_ms:Math.round(med(v.cold.map(x=>x.readyMs))),warm_ready_ms:v.warm.map(x=>Math.round(x.readyMs)),warm_median_ms:Math.round(med(v.warm.map(x=>x.readyMs))),cold_transferred_bytes:v.cold.map(x=>x.transferredBytes),warm_transferred_bytes:v.warm.map(x=>x.transferredBytes),heap_MB:Math.round(med(v.cold.map(x=>x.heap))/1e6),wasmMem_MB:Math.round(v.cold[0].wasmMem/1e6),cold_files:v.cold[0].files};
console.log(JSON.stringify(sum,null,1));await browser.close();srv.close();
