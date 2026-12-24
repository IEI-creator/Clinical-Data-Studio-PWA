import {execFileSync} from 'node:child_process';
import {cp, mkdir, readdir, readFile, writeFile, rm} from 'node:fs/promises';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
const pkg='node_modules/pdfjs-dist';
await rm('dist',{recursive:true,force:true});
await cp('site','dist',{recursive:true});
execFileSync('python3',['ontology_build.py','dist/ontology-data.js'],{stdio:'inherit'});
await mkdir('dist/vendor',{recursive:true});
for(const f of ['pdf.mjs','pdf.worker.mjs'])await cp(join(pkg,'legacy/build',f),join('dist/vendor',f));
for(const d of ['cmaps','standard_fonts','wasm','iccs','LICENSE'])await cp(join(pkg,d),join('dist/vendor',d),{recursive:true});
async function walk(dir,prefix=''){let result=[];for(const e of await readdir(dir,{withFileTypes:true})){const p=prefix+e.name;if(e.isDirectory())result.push(...await walk(join(dir,e.name),p+'/'));else result.push(p);}return result;}
const assets=(await walk('dist')).sort();const hash=createHash('sha256');for(const f of assets){hash.update(f);hash.update(await readFile(join('dist',f)));}const version=hash.digest('hex').slice(0,16);
await writeFile('dist/sw.js',`const PREFIX='clinical-data-studio:'+self.registration.scope+':';\nconst CACHE=PREFIX+'${version}';\nconst ASSETS=${JSON.stringify(assets)};\nconst URLS=ASSETS.map(p=>new URL(p,self.registration.scope).href);\nconst ROOT=new URL('./',self.registration.scope).href;\nself.addEventListener('install',e=>e.waitUntil((async()=>{const c=await caches.open(CACHE);for(let i=0;i<URLS.length;i+=16)await c.addAll(URLS.slice(i,i+16).map(u=>new Request(u,{cache:'reload'})));await self.skipWaiting();})()));\nself.addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith(PREFIX)&&k!==CACHE)await caches.delete(k);await self.clients.claim();})()));\nself.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;const u=new URL(e.request.url);if(u.origin!==self.location.origin)return;const key=u.href===ROOT?new URL('index.html',ROOT).href:u.href;if(!URLS.includes(key))return;e.respondWith((async()=>{const c=await caches.open(CACHE);return await c.match(key)||Response.error();})());});\n`);
console.log('Build ready: '+assets.length+' static assets.');
