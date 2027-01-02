/* Same-origin bridge for the configured, unchanged Anatomy source and for the
   PrepLadder figure copies in the private R2 bucket bound as FIGURES. */
const SOURCE_URL=__ANATOMY_SOURCE_URL__;
const ROBOTS_DIRECTIVES='noindex, nofollow, noarchive, nosnippet, noimageindex';
const SECURITY_HEADERS=__WEB_SECURITY_HEADERS__;
function excludeFromSearch(response) {
  const headers=new Headers(response.headers);
  headers.set('X-Robots-Tag',ROBOTS_DIRECTIVES);
  for(const [name,value] of Object.entries(SECURITY_HEADERS))headers.set(name,value);
  return new Response(response.body,{status:response.status,statusText:response.statusText,headers});
}
const FIGURE_TYPES={webp:'image/webp',png:'image/png',jpg:'image/jpeg',gif:'image/gif'};
async function figure(request,env,name) {
  const type=FIGURE_TYPES[name.split('.').pop()];
  const object=type&&env.FIGURES?await env.FIGURES.get(name,{onlyIf:request.headers}):null;
  if(!object)return new Response('Figure not found',{status:404,headers:{'Cache-Control':'no-store'}});
  // A name is never reused for another picture, so a browser may keep it for good.
  const headers={'Content-Type':type,ETag:object.httpEtag,'Cache-Control':'private, max-age=31536000, immutable'};
  if(!object.body)return new Response(null,{status:304,headers});
  headers['Content-Length']=String(object.size);
  return new Response(request.method==='HEAD'?null:object.body,{headers});
}
export default {
  async fetch(request,env) {
    const path=new URL(request.url).pathname;
    if(path.startsWith('/figures/')&&['GET','HEAD'].includes(request.method)){
      try{return excludeFromSearch(await figure(request,env,path.slice(9)));}
      catch{return excludeFromSearch(new Response('Figure temporarily unavailable',{status:502,headers:{'Cache-Control':'no-store'}}));}
    }
    if(path!=='/anatomy-source.pdf')return excludeFromSearch(await env.ASSETS.fetch(request));
    if(!['GET','HEAD'].includes(request.method))return excludeFromSearch(new Response('Method not allowed',{status:405,headers:{Allow:'GET, HEAD'}}));
    const headers=new Headers();
    for(const key of ['Range','If-Range','If-None-Match','If-Modified-Since'])if(request.headers.has(key))headers.set(key,request.headers.get(key));
    try {
      const upstream=await fetch(SOURCE_URL,{method:request.method,headers});
      // Pass through only what byte-range streaming and caching need; upstream
      // cookies, CORS grants and server banners never reach this origin.
      const out=new Headers();
      for(const key of ['Content-Length','Content-Range','Accept-Ranges','ETag','Last-Modified','Cache-Control'])if(upstream.headers.has(key))out.set(key,upstream.headers.get(key));
      out.set('Content-Type','application/pdf');out.set('X-Content-Type-Options','nosniff');
      // Streaming preserves byte ranges and avoids buffering the 46 MB PDF.
      return excludeFromSearch(new Response(upstream.body,{status:upstream.status,headers:out}));
    } catch {return excludeFromSearch(new Response('Source PDF temporarily unavailable',{status:502}));}
  }
};
