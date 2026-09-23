import fs from 'node:fs/promises';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const source=await fs.readFile(new URL('../sw.js',import.meta.url),'utf8');
const handlers={}, stores=new Map(), deleted=[], writes=[];
let mode='online';
const origin='http://localhost';
const key=request=>new URL(typeof request==='string'?request:request.url,origin).href;
const response=(url)=>({ok:true,type:'basic',redirected:mode==='redirect',body:'resource:'+new URL(url,origin).pathname,headers:{get:()=>mode==='private'?'PRIVATE, NO-STORE':'public'},clone(){return {...this}}});
async function network(request){if(mode==='offline')throw new Error('offline');return response(typeof request==='string'?request:request.url)}
async function open(name){
 if(!stores.has(name))stores.set(name,new Map());const data=stores.get(name);
 return {addAll:async urls=>{for(const url of urls)data.set(key(url),await network(url))},put:async(req,res)=>{writes.push(key(req));data.set(key(req),res)},match:async req=>data.get(key(req))};
}
const caches={open,keys:async()=>[...stores.keys()],delete:async name=>{deleted.push(name);return stores.delete(name)},match:async req=>{for(const data of stores.values()){if(data.has(key(req)))return data.get(key(req))}}};
vm.runInNewContext(source,{URL,Promise,caches,fetch:network,self:{location:{origin},addEventListener:(type,fn)=>handlers[type]=fn}});
let task;handlers.install({waitUntil:p=>task=p});await task;
const allKeys=()=>[...stores.values()].flatMap(data=>[...data.keys()]);
assert(allKeys().every(url=>new URL(url).pathname==='/offline.html'||new URL(url).pathname.startsWith('/assets/')));
async function request(path,method='GET',navigation=false){let result=null;handlers.fetch({request:{url:new URL(path,origin).href,method,mode:navigation?'navigate':'cors'},respondWith:p=>result=p});return result===null?null:await result}
for(const path of ['/profil','/savat','/rasmiylashtirish','/buyurtma/TEST','/sessiya-tokeni']){
 assert.equal(await request(path),null);assert.equal(await request(path,'POST'),null);
 const result=await request(path,'GET',true);assert.equal(result.body,'resource:'+path);
 assert(!allKeys().includes(key(path)));
}
mode='offline';
for(const path of ['/profil','/savat','/rasmiylashtirish','/buyurtma/TEST','/katalog'])assert.equal((await request(path,'GET',true)).body,'resource:/offline.html');
for(const path of ['/assets/marketplace.css','/assets/original/app.js','/assets/icon-192.png','/assets/photo-pending.svg'])assert.equal((await request(path)).body,'resource:'+path);
mode='online';await request('/assets/marketplace.css');assert.equal(writes.length,1);
mode='private';await request('/assets/pwa.js');assert.equal(writes.length,1);
mode='redirect';await request('/assets/pwa.js');assert.equal(writes.length,1);
assert.equal(await request('/assets/pwa.js?token=test'),null);
assert.equal(await request('https://example.test/assets/pwa.js'),null);
stores.set('hao-public-obsolete',new Map());stores.set('unrelated-app',new Map());
handlers.activate({waitUntil:p=>task=p});await task;
assert(deleted.includes('hao-public-obsolete'));assert(stores.has('unrelated-app'));
assert(!allKeys().some(url=>['/profil','/savat','/rasmiylashtirish','/buyurtma','/sessiya-tokeni'].some(path=>new URL(url).pathname.startsWith(path))));
console.log('PASS: real in-memory cache hits offline; private GET/POST/navigation excluded; generic offline only; private/no-store/redirect/query/external excluded; scoped cache upgrade');
