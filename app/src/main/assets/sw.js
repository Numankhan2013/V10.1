/* NK QBank PWA service worker. BUILD_VERSION is replaced in the web artifact. */
const BUILD_VERSION='dev';
const SHELL_CACHE=`nk-qbank-shell-${BUILD_VERSION}`;
const RUNTIME_CACHE=`nk-qbank-runtime-${BUILD_VERSION}`;
// Content-hashed figures live in one unversioned cache that survives deploys.
// It fills as figures are viewed; NK_MEDIA_SYNC downloads all ~600 MB on request.
const MEDIA_CACHE='nk-qbank-media';
// On-demand WebP exhibits live in their own persistent cache so viewing UWorld
// figures never evicts scripts from RUNTIME_CACHE and NK_MEDIA_SYNC never prunes them.
const IMAGE_CACHE='nk-qbank-images';
const SHELL=['./app.css','./redesign/nk-pdf-loader.js','./redesign/nk-viewer.js','./pdf_glyph_repairs.json','./redesign/nk-feel.js','./redesign/vendor/motion-12.23.12.min.js','./redesign/nk-icons.js','./redesign/nk-redesign.js','./redesign/fonts/Geist-Variable.woff2','./redesign/fonts/GeistMono-Variable.woff2','./vendor/ts-fsrs/ts-fsrs-5.4.2.umd.js','./vendor/ts-fsrs/LICENSE','./','./index.html','./manifest.webmanifest','./qbank-config.js','./nk-store.js','./qbank-icon-192.png','./qbank-icon-512.png','./nk-icon-maskable-192.png','./nk-icon-maskable-512.png','./apple-touch-icon.png','./nk-icon.svg','./favicon-32.png','./subjects_qbank_data.js','./qbank_data.js','./source_visual_metadata.js','./source_visual_renderer.js','./biochemistry_source_solution_map.js','./subject_source_solution_maps.js','./physiology_image_pages.js','./web_pdf_renderer.mjs','./vendor/pdfjs/pdf.min.mjs','./vendor/pdfjs/pdf.worker.min.mjs'];
const MEDIA=[];
// Never store a response that is not this app's own file. 'basic' means the
// final URL is same-origin, so a redirect to the Cloudflare Access login page
// never qualifies, and HTML is only accepted where a page was asked for.
function storable(response,url){
  if(!response||!response.ok||response.type!=='basic')return false;
  const html=/text\/html/.test(response.headers.get('content-type')||'');
  const page=url.pathname.endsWith('/')||url.pathname.endsWith('.html');
  return html===page;
}
async function plainResponse(response,textOverride){
  const headers=new Headers(response.headers);
  headers.delete('content-encoding');
  headers.delete('content-length');
  const body=textOverride!==undefined?textOverride:await response.blob();
  return new Response(body,{status:response.status,statusText:response.statusText,headers});
}
function pageBuildVersion(html){
  const metas=html.match(/<meta\b[^>]*>/gi)||[];
  for(const tag of metas){
    if(!/\bname\s*=\s*["']nk-qbank-build["']/i.test(tag))continue;
    const m=/\bcontent\s*=\s*["']([^"']*)["']/i.exec(tag);
    if(m)return m[1];
  }
  return null;
}
async function matchCurrent(request,includeMedia=false){
  const names=includeMedia?[SHELL_CACHE,RUNTIME_CACHE,MEDIA_CACHE,IMAGE_CACHE]:[SHELL_CACHE,RUNTIME_CACHE];
  for(const name of names){const cache=await caches.open(name);const hit=await cache.match(request);if(hit)return hit;}
  return undefined;
}
async function precache(cache,path){
  const url=new URL(path,self.registration.scope),response=await fetch(url,{cache:'no-cache'});
  if(!storable(response,url))throw new Error(`Unusable shell file ${path}`);
  // Pages answers /index.html with a same-origin redirect to /; a redirected
  // response cannot answer a navigation, so store a plain copy.
  await cache.put(url,response.redirected?await plainResponse(response):response);
}
// The page itself must install; a missing optional file is fetched on first use
// instead of leaving every client on the previous build forever.
self.addEventListener('install',event=>event.waitUntil(caches.open(SHELL_CACHE).then(async cache=>{
  await Promise.all(['./','./index.html'].map(path=>precache(cache,path)));
  await Promise.all(SHELL.filter(path=>path!=='./'&&path!=='./index.html').map(path=>precache(cache,path).catch(()=>{})));
})));
const RUNTIME_LIMIT=300;
let trimming=null;
function trimRuntime(){
  if(trimming)return;
  trimming=caches.open(RUNTIME_CACHE).then(async cache=>{const keys=await cache.keys();for(const key of keys.slice(0,Math.max(0,keys.length-RUNTIME_LIMIT)))await cache.delete(key);}).finally(()=>{trimming=null;});
}
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>key.startsWith('nk-qbank-')&&key!==MEDIA_CACHE&&key!==IMAGE_CACHE&&key!==SHELL_CACHE&&key!==RUNTIME_CACHE).map(key=>caches.delete(key)))).then(()=>self.clients.claim())));
function isCloud(url){return /(?:^|\.)(?:googleapis\.com|firebaseio\.com)$/.test(url.hostname);}
function isOnDemandImage(url){return /\.webp$/i.test(url.pathname);}
let mediaPaths=null;
function mediaUrl(path){return new URL(path,self.registration.scope).href;}
function isMedia(url){if(!mediaPaths)mediaPaths=new Set(MEDIA.map(mediaUrl));return mediaPaths.has(url.href.split('#')[0]);}
async function tell(data){for(const client of await self.clients.matchAll({includeUncontrolled:true}))client.postMessage(data);}
let mediaRun=null;
function syncMedia(){
  // Resumable: each run fetches only what is missing, tolerates failures and
  // prunes figures that are no longer part of the current build.
  if(mediaRun)return mediaRun;
  mediaRun=(async()=>{
    const cache=await caches.open(MEDIA_CACHE);
    const wanted=new Set(MEDIA.map(mediaUrl));
    const have=new Set();
    for(const request of await cache.keys()){if(wanted.has(request.url))have.add(request.url);else await cache.delete(request);}
    const missing=[...wanted].filter(url=>!have.has(url));
    let done=wanted.size-missing.length,failed=0,next=0;
    void tell({type:'NK_MEDIA_PROGRESS',done,total:wanted.size,failed});
    const worker=async()=>{
      while(next<missing.length){
        const url=missing[next++];
        try{const response=await fetch(url);if(storable(response,new URL(url)))await cache.put(url,response);else failed++;}catch{failed++;}
        done++;
        if(done%25===0)void tell({type:'NK_MEDIA_PROGRESS',done,total:wanted.size,failed});
      }
    };
    await Promise.all(Array.from({length:4},worker));
    void tell({type:'NK_MEDIA_PROGRESS',done,total:wanted.size,failed,complete:true});
  })().finally(()=>{mediaRun=null;});
  return mediaRun;
}
// PDF.js reads source PDFs in byte ranges. caches.match ignores the Range header, so a
// cached full PDF would answer every range with the whole file; slice it instead.
async function rangeResponse(request){
  const cached=await caches.match(request.url);
  const m=/^bytes=(\d*)-(\d*)$/.exec(request.headers.get('range')||'');
  if(!cached||cached.status!==200||!m||(!m[1]&&!m[2]))return fetch(request);
  const blob=await cached.blob(),size=blob.size;
  const start=m[1]?Number(m[1]):Math.max(0,size-Number(m[2]));
  const end=m[1]&&m[2]?Math.min(Number(m[2]),size-1):size-1;
  if(start>end)return new Response(null,{status:416,headers:{'Content-Range':`bytes */${size}`}});
  const headers=new Headers(cached.headers);
  headers.set('Content-Type',cached.headers.get('content-type')||'application/octet-stream');
  headers.set('Content-Range',`bytes ${start}-${end}/${size}`);
  headers.set('Content-Length',String(end-start+1));
  headers.set('Accept-Ranges','bytes');
  return new Response(blob.slice(start,end+1),{status:206,statusText:'Partial Content',headers});
}
self.addEventListener('fetch',event=>{
  if(event.request.method!=='GET')return;
  const url=new URL(event.request.url);if(isCloud(url))return;
  if(event.request.mode==='navigate'){
    const indexUrl=new URL('./index.html',self.registration.scope);
    const cachedIndex=()=>caches.open(SHELL_CACHE).then(cache=>cache.match(indexUrl));
    const network=fetch(event.request).then(response=>{const scope=new URL(self.registration.scope).pathname,path=url.pathname;const appShell=path===scope||path===scope+'index.html';if(appShell&&storable(response,url)){const copy=response.clone();copy.text().then(async html=>{if(pageBuildVersion(html)!==BUILD_VERSION)return;const cache=await caches.open(SHELL_CACHE);await cache.put(indexUrl,await plainResponse(copy,html));}).catch(()=>{});}return response;});
    // On a slow connection the saved copy opens after 3 s instead of a blank wait;
    // the network copy still refreshes the cache for next time.
    const slow=new Promise(resolve=>setTimeout(resolve,3000)).then(cachedIndex).then(cached=>cached||network);
    event.respondWith(Promise.race([network,slow]).catch(cachedIndex));return;
  }
  if(url.origin!==self.location.origin)return;
  // PrepLadder figures total about 9 GB. The browser's own cache holds the recent ones and may
  // drop them; kept here they could fill the site's storage, which also holds the progress.
  if(url.pathname.startsWith(new URL('./figures/',self.registration.scope).pathname))return;
  if(event.request.headers.has('range')){event.respondWith(rangeResponse(event.request));return;}
  event.respondWith(matchCurrent(event.request,true).then(cached=>cached||fetch(event.request).catch(()=>new Promise(resolve=>setTimeout(resolve,400)).then(()=>fetch(event.request))).then(response=>{if(storable(response,url)){const copy=response.clone(),media=isMedia(url),image=!media&&isOnDemandImage(url),target=media?MEDIA_CACHE:image?IMAGE_CACHE:RUNTIME_CACHE;caches.open(target).then(cache=>cache.put(event.request,copy)).then(()=>{if(!media&&!image)trimRuntime();});}return response;})));
});
self.addEventListener('message',event=>{
  if(event.data==='SKIP_WAITING')self.skipWaiting();
  if(event.data?.type==='NK_QBANK_VERSION')event.ports?.[0]?.postMessage({version:BUILD_VERSION});
  if(event.data?.type==='NK_MEDIA_SYNC')event.waitUntil(syncMedia());
});
