/* Node 18+. Check this repository’s own offline page with simulated controls. */
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'Who_gets_the_floor.html'),'utf8');
assert.ok(html.includes("default-src 'none'"));
assert.doesNotMatch(html,/\b(?:href|src|srcset|action)\s*=|\b(?:fetch|XMLHttpRequest|localStorage|sessionStorage|WebSocket|sendBeacon|innerHTML|eval)\b/);
let printed=0, focused=false;
function make(tag){
  let text='';
  const events={};
  return {tag,checked:false,disabled:false,children:[],value:'',
    set textContent(s){text=s;this.children=[];},get textContent(){return text;},
    append(...kids){this.children.push(...kids);},
    addEventListener(kind,f){events[kind]=f;},
    fire(kind='click'){events[kind]();},
    focus(){focused=true;}
  };
}
const els={};
for(const [,tag,id] of html.matchAll(/<(\w+)\b[^>]*?\sid="([^"]+)"/g)){
  assert.ok(!els[id],id);els[id]=make(tag);
}
const parts=Array.from(html.matchAll(/<script id="(\w+)">([\s\S]*?)<\/script>/g));
assert.deepEqual(parts.map(m=>m[1]),['model','interface']);
const ctx={document:{getElementById:key=>els[key],createElement:make},window:{print(){printed++;}}};
vm.runInNewContext(parts.map(m=>m[2]).join('\n')+'\nthis.seating=boxes;',ctx,{timeout:1500});
assert.equal(ctx.seating.length,8);
assert.equal(els.total.textContent,'600 credits');
const choose=(ids)=>{
  ctx.seating.forEach((b,i)=>{b.input.checked=ids.includes('ABCDEFGH'[i]);});
  ctx.seating[3].input.fire('change');
};
let tests=0;
for(let round=0;round<3;round++){
  // Independent calculation from the fully attended cost less net travel savings.
  const saving={A:20,B:70,C:30,D:60,E:90,F:80,G:40,H:50};
  const pass=[];
  for(let mask=0;mask<256;mask++){
    const pick=Object.keys(saving).filter((k,i)=>mask&(1<<i));
    const total=600-pick.reduce((v,k)=>v+saving[k],0)+(pick.length?[50,50,51][round]:0);
    const allowed=pick.length<=2 && pick.every(k=>(round?'DEFH':'BDEFH').includes(k))
                  && !['AB','CD','EF','GH'].includes(pick.join('')) && total<=520;
    const result=ctx.inspect(mask,round);
    assert.equal(result.cost,total);assert.equal(result.valid,allowed);
    assert.equal(result.repeat,pick.filter(k=>'BE'.includes(k)).length);
    if(allowed){
      pass.push(pick.join('')+' '+total);
      assert.equal(result.result.startsWith('Keep'),total<=500);
    }
    tests++;
  }
  const displayed=Array.from(ctx.alternatives(round),p=>p.seats.join('')+' '+p.cost);
  assert.deepEqual(displayed.sort(),pass.sort());
  if(round===0)assert.deepEqual(pass.filter(t=>Number(t.slice(3))<=500),['BE 490','BF 500','DE 500']);
  if(round===1)assert.deepEqual(pass,['DE 500','DF 510','EH 510','FH 520']);
  if(round===2)assert.deepEqual(pass,['DE 501','DF 511','EH 511']);
}
choose('BE');
assert.equal(els.total.textContent,'490 credits');
els.r1.checked=true;els.r1.fire('change');
assert.equal(ctx.seating[1].input.disabled,true);
assert.equal(ctx.seating[1].input.checked,false);
assert.equal(els.options.children.length,4);
choose('EF');assert.match(els.status.textContent,/Islands/);
choose('DEH');assert.match(els.status.textContent,/only two/);
choose('DE');assert.match(els.status.textContent,/Keep/);
els.r2.checked=true;els.r2.fire('change');
assert.equal(els.total.textContent,'501 credits');
assert.match(els.status.textContent,/Cancel/);
assert.equal(els.options.children.length,3);
els.note.value='<a private example>';els.note.fire('input');
els.print.fire();assert.equal(printed,1);assert.equal(els.copy.textContent,els.note.value);
els.empty.fire();assert.equal(els.total.textContent,'600 credits');
assert.equal(els.note.value,'<a private example>');
els.erase.fire();assert.equal(els.copy.textContent,'');assert.ok(focused);
console.log(tests+' assignments checked, including prohibited choices. Withdrawal, alternatives, printing and reset handlers passed.');
