#!/usr/bin/env python3
"""Exercise Pages search exclusion without reading or changing source content."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
from web_security_policy import HEADERS
DIRECTIVES = "noindex, nofollow, noarchive, nosnippet, noimageindex"
spec = importlib.util.spec_from_file_location("web_dist_test", ROOT / "tools/build_web_dist.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

with tempfile.TemporaryDirectory() as directory:
    base = Path(directory)
    assets = base / "assets"
    assets.mkdir()
    (assets / "index.html").write_text('<html><head><meta name="robots" content="index"></head><body>Study</body></html>')
    # The build checks that the generated files the page loads are in the
    # output, so the fixture must carry them too.
    (assets / "biochemistry_source_solution_map.js").write_text("window.NK_BIOCHEM_SOURCE_SOLUTION_MAP={};\n")
    (assets / "subject_source_solution_maps.js").write_text("window.NK_SUBJECT_SOURCE_SOLUTION_MAPS={};\n")
    (assets / "sw.js").write_text("const BUILD_VERSION='dev';\nconst SHELL=['./index.html'];\n")
    (assets / "source_visuals").mkdir()
    (assets / "source_visuals/example.png").write_bytes(b"fixture-image")
    (assets / "Biochemistry_QBank_Source.pdf").write_bytes(b"fixture-pdf")
    with (assets / "Anatomy_QBank_Source.pdf").open("wb") as oversized:
        oversized.truncate(builder.PAGES_FILE_LIMIT + 1)
    for anatomy_url in ("https://source.example/anatomy.pdf", ""):
        (assets / "qbank-config.js").write_text("window.NK_QBANK_FIREBASE_CONFIG = " + json.dumps({"anatomyPdfUrl": anatomy_url}) + ";\n")
        out = base / ("with-worker" if anatomy_url else "without-worker")
        # The real filled page may exist in build/app from the data step; this
        # fixture must exercise the fixture page, not the developer's build.
        with patch.object(builder, "ASSETS", assets), patch.object(builder, "BUILT_PAGE", base / "missing-filled-page.html"), patch.object(sys, "argv", ["build_web_dist.py", "--out", str(out), "--version", "fixture"]), contextlib.redirect_stdout(io.StringIO()):
            builder.main()
        page = (out / "index.html").read_text()
        assert page.count('name="robots"') == 1 and f'content="{DIRECTIVES}"' in page
        assert 'name="nk-qbank-build" content="fixture"' in page
        assert (out / "robots.txt").read_text() == "User-agent: *\nDisallow: /\n"
        headers = (out / "_headers").read_text()
        assert headers.startswith("/*\n  X-Robots-Tag: " + DIRECTIVES + "\n")
        for name, value in HEADERS.items():
            assert '  ' + name + ': ' + value + '\n' in headers
        assert "/sw.js\n  Cache-Control: no-cache" in headers
        assert "/source_visuals/*\n  Cache-Control: public, max-age=31536000, immutable" in headers
        assert "/vendor/*\n  Cache-Control: public, max-age=31536000, immutable" in headers
        assert (out / "source_visuals/example.png").read_bytes() == b"fixture-image"
        assert (out / "Biochemistry_QBank_Source.pdf").read_bytes() == b"fixture-pdf"
        assert not (out / "_redirects").exists()
        missing = (out / "404.html").read_text()
        assert f'content="{DIRECTIVES}"' in missing and "<script" not in missing
        assert "/data/*\n  Cache-Control: public, max-age=31536000, immutable" in headers
        if anatomy_url:
            assert json.loads((out / "_routes.json").read_text()) == {"version": 1, "include": ["/anatomy-source.pdf", "/figures/*"], "exclude": []}
            assert '"anatomyPdfUrl": "./anatomy-source.pdf"' in (out / "qbank-config.js").read_text()
            worker_source = (out / "_worker.js").read_text().replace("export default {", "const worker = {", 1)
            harness = r'''
const assert=(ok,message)=>{if(!ok)throw Error(message);};
const tag='noindex, nofollow, noarchive, nosnippet, noimageindex';
function excluded(response){
  assert(response.headers.get('X-Robots-Tag')===tag,'missing search exclusion');
  assert((response.headers.get('Content-Security-Policy')||'').includes("frame-ancestors 'none'"),'missing frame restriction');
  assert((response.headers.get('Content-Security-Policy')||'').includes("object-src 'none'"),'missing plugin restriction');
  assert(response.headers.get('X-Frame-Options')==='DENY','missing legacy frame restriction');
  assert(response.headers.get('X-Content-Type-Options')==='nosniff','missing MIME protection');
  assert(response.headers.get('Referrer-Policy')==='strict-origin-when-cross-origin','missing referrer restriction');
}
const requestHeaders={Range:'bytes=0-3','If-Range':'original','If-None-Match':'original','If-Modified-Since':'Wed, 01 Oct 2025 00:00:00 GMT'};
let upstreamRequest;
globalThis.fetch=async(url,options)=>{
  upstreamRequest={url,options};
  return new Response('%PDF',{status:206,headers:{'Content-Range':'bytes 0-3/100','Accept-Ranges':'bytes','ETag':'original','Cache-Control':'public, max-age=3600','Set-Cookie':'upstream=1','Access-Control-Allow-Origin':'*','Server':'upstream'}});
};
let response=await worker.fetch(new Request('https://app.example/anatomy-source.pdf',{headers:requestHeaders}),{});
excluded(response);assert(response.status===206,'range status');assert(await response.text()==='%PDF','stream bytes');
assert(response.headers.get('Content-Range')==='bytes 0-3/100','range header');
assert(response.headers.get('ETag')==='original','validator');assert(response.headers.get('Cache-Control')==='public, max-age=3600','upstream cache');
assert(response.headers.get('Content-Type')==='application/pdf','PDF type');
for(const key of ['Set-Cookie','Access-Control-Allow-Origin','Server'])assert(!response.headers.has(key),'upstream header leaked: '+key);
assert(upstreamRequest.url==='https://source.example/anatomy.pdf','source unchanged');
for(const [key,value] of Object.entries(requestHeaders))assert(upstreamRequest.options.headers.get(key)===value,'forwarded '+key);
for(const path of ['/index.html','/Biochemistry_QBank_Source.pdf','/source_visuals/example.png','/sw.js','/robots.txt','/unknown/dynamic/path']){
  let received;
  response=await worker.fetch(new Request('https://app.example'+path),{ASSETS:{fetch:async(request)=>{received=request;return new Response('unchanged',{status:200,headers:{'Cache-Control':'public, max-age=31536000, immutable','ETag':'asset'}});}}});
  excluded(response);assert(await response.text()==='unchanged','asset bytes');assert(new URL(received.url).pathname===path,'fallthrough route');
  assert(response.headers.get('Cache-Control')==='public, max-age=31536000, immutable','asset cache');assert(response.headers.get('ETag')==='asset','asset validator');
}
for(const status of [301,304,404]){
  response=await worker.fetch(new Request('https://app.example/fallback'),{ASSETS:{fetch:async()=>new Response(status===304?null:'fallback',{status,headers:{Location:'/index.html'}})}});
  excluded(response);assert(response.status===status,'fallback status');assert(response.headers.get('Location')==='/index.html','fallback location');
}
response=await worker.fetch(new Request('https://app.example/anatomy-source.pdf',{method:'POST'}),{});
excluded(response);assert(response.status===405&&response.headers.get('Allow')==='GET, HEAD','method rejection');
globalThis.fetch=async(url,options)=>{assert(options.method==='HEAD','head forwarding');return new Response(null,{status:200,headers:{'Content-Length':'100'}});};
response=await worker.fetch(new Request('https://app.example/anatomy-source.pdf',{method:'HEAD'}),{});
excluded(response);assert(response.status===200&&await response.text()===''&&response.headers.get('Content-Length')==='100','head response');
globalThis.fetch=async()=>new Response(null,{status:304,headers:{ETag:'original'}});
response=await worker.fetch(new Request('https://app.example/anatomy-source.pdf'),{});excluded(response);assert(response.status===304,'PDF not modified');
globalThis.fetch=async()=>{throw Error('offline');};
response=await worker.fetch(new Request('https://app.example/anatomy-source.pdf'),{});excluded(response);assert(response.status===502,'source error');
// PrepLadder figure copies come from the private bucket; anything else there is a plain 404.
const asked=[];
const FIGURES={get:async(name,options)=>{asked.push(name);if(name==='down.webp')throw Error('R2');if(name!=='a1.webp')return null;
  return {httpEtag:'"e"',size:4,body:options.onlyIf.get('If-None-Match')==='"e"'?undefined:'WEBP'};}};
const ask=(path,init,env={FIGURES})=>worker.fetch(new Request('https://app.example/figures/'+path,init),env);
response=await ask('a1.webp');excluded(response);assert(response.status===200&&await response.text()==='WEBP','figure bytes');
assert(response.headers.get('Content-Type')==='image/webp'&&response.headers.get('Cache-Control')==='private, max-age=31536000, immutable','figure headers');
response=await ask('a1.webp',{headers:{'If-None-Match':'"e"'}});excluded(response);assert(response.status===304,'figure not modified');
response=await ask('a1.webp',{method:'HEAD'});assert(response.status===200&&await response.text()==='','figure head');
for(const [path,env,status] of [['none.webp',{FIGURES},404],['a1.html',{FIGURES},404],['a1.webp',{},404],['down.webp',{FIGURES},502]]){
  response=await ask(path,{},env);excluded(response);assert(response.status===status,path+' '+response.status);assert(response.headers.get('Cache-Control')==='no-store','a miss is not cached');
}
assert(!asked.includes('a1.html'),'only pictures are looked up');
console.log('CRAWLER_WORKER_OK static/dynamic/pdf/errors/ranges/validators/head/cache/body');
'''
            script = base / "worker-test.mjs"
            script.write_text(worker_source + harness)
            subprocess.run(["node", str(script)], check=True)
        else:
            assert not (out / "_worker.js").exists()
            assert not (out / "_routes.json").exists()

print("CRAWLER_EXCLUSION_OK robots/meta/global_headers/worker_fallthrough/cache_unchanged/content_unchanged")
