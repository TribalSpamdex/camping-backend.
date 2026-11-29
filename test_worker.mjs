import assert from 'node:assert/strict';
import fs from 'node:fs';
const {default:worker}=await import('data:text/javascript;base64,'+Buffer.from(fs.readFileSync('worker.js')).toString('base64'));
for(const [path,status] of [['/health',200],['/osm',400],['/osm?lat=&lon=',400],['/osm?lat=abc&lon=-4',400],['/osm?lat=91&lon=0',400],['/osm?lat=51&lon=-4&radius=99',400],['/nothing',404]]){const r=await worker.fetch(new Request('https://test.invalid'+path),{},{});assert.equal(r.status,status,path);if(status>=400)assert.equal(r.headers.get('cache-control'),'no-store');assert.equal(r.headers.get('access-control-allow-origin'),'*');console.log('PASS',path,status);}
const options=await worker.fetch(new Request('https://test.invalid/osm',{method:'OPTIONS'}),{},{});assert.equal(options.status,200);console.log('PASS preflight');
