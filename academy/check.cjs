/* Run with Node 18+ on this repository's trusted teaching file.
   The small element doubles exercise the handlers, not real layout or printing. */
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'Change_one_fact.html'),'utf8');
const scripts=Array.from(html.matchAll(/<script id="(\w+)">([\s\S]*?)<\/script>/g));
assert.deepEqual(scripts.map(s=>s[1]),['models','interface']);
assert.doesNotMatch(html,/\b(?:src|href|action|srcset)\s*=\s*["']|\b(?:fetch|XMLHttpRequest|localStorage|sessionStorage|WebSocket|sendBeacon|eval|innerHTML)\b/);
assert.ok(html.includes("default-src 'none'"));
let focused,printed=0;
function element(tag){
  const listeners={};
  return {tag,children:[],textContent:'',value:'',
    setAttribute(k,v){this[k]=v;},
    focus(){focused=this;},
    append(...kids){this.children.push(...kids);},
    replaceChildren(...kids){this.children=kids;},
    querySelector(t){return this.children.find(k=>k.tag===t);},
    addEventListener(k,f){listeners[k]=f;},
    fire(k='click',e={}){return listeners[k](e);}
  };
}
const nodes={};
for(const [,tag,id] of html.matchAll(/<(\w+)[^>]*?\sid="([^"]+)"/g)){
  assert.ok(!nodes[id]);nodes[id]=element(tag);
}
const dom={createElement:element,getElementById:id=>nodes[id]};
const context={document:dom,window:{print(){printed++;}}};
vm.runInNewContext(scripts.map(s=>s[2]).join('\n')+'\nthis.cases=labs;',context,{timeout:2000});
const labs=context.cases;
assert.equal(labs.length,7);
const tested=Array(7).fill(0);
function run(i,...args){
  tested[i]++;
  return labs[i].run(args);
}
// A single excluded ballot might come from any class. Count majorities directly.
for(let a=12;a<=15;a++){
  const x=run(0,a),counts=[a,22-a,5,2];
  const physical=counts.flatMap((k,i)=>Array(k).fill(i));
  const decisions=new Set();
  physical.forEach((kind,pos)=>{
    const candidates=physical.filter((v,j)=>j!==pos&&v!==3);
    const aWins=candidates.filter(v=>v===0).length>candidates.filter(v=>v!==0).length;
    assert.equal(x.rows[kind].order.startsWith('Certify'),aWins);
    decisions.add(aWins);
  });
  assert.equal(x.action.startsWith('Repeat'),decisions.size>1);
  if(decisions.size===1)assert.equal(x.action.startsWith('Certify'),decisions.has(true));
}
// Independent invoice reconciliation from the supported and missing lines.
[5140,5140,5230,5320,5320,5320,5420].forEach((pay,k)=>{
  const x=run(1,k);
  assert.equal(x.pay,pay);assert.equal(x.hold+pay,5900);
});
for(let q=1;q<=11;q++){
  const x=run(2,q);
  const sums=[0,2,4,4,6,6,8,10];
  assert.equal(x.count,sums.filter(n=>n===q-1).length);
  assert.deepEqual(Array.from(x.rows,y=>y.yes),sums);
  if(q===7)assert.deepEqual(Array.from(x.rows.filter(t=>t.critical),r=>r.who),['North + Islands','South + Islands']);
}
for(let x=0;x<=1200;x++)for(let b=0;b<=1;b++){
  const y=run(3,x,b),cost=300*b;
  assert.deepEqual(Array.from(y.daily),[1200,450,450,x-350,x-700,1200].map(v=>v-cost));
  assert.equal(y.low>=150,x>=850+cost);
  assert.equal(y.first<0,x>=700+cost);
  assert.equal(y.action.startsWith('Minimum'),x>=850+cost);
}
for(const baseline of [0,45000,59999,60000,60001,79999,80000,80001,95000]){
  for(const extra of [0,1,15000,20000,35000,100000]){
    const r=run(4,baseline,extra);
    assert.equal(r.total,430000+(65000-30000)+(95000-baseline)+extra);
    assert.equal(r.action.startsWith('Hearing'),baseline<60000+extra);
  }
}
for(let n=0;n<=100;n++)for(let t=0;t<=10;t++){
  const r=run(5,n,t);
  assert.equal(r.correct,792+78+100-n+17);
  assert.equal(r.pass,n<=3);
  assert.equal(r.left,t>=6?0:2);
  if(n===12)assert.ok(r.detail.join(' ').includes('41.4%'));
}
for(let i=0;i<=8;i++)for(let cap=8;cap<=12;cap++){
  const x=run(6,i,cap);
  let k=0;while((i+k)/(8+k)<0.25)k++;
  assert.equal(x.need,k);assert.equal(x.fits,8+k<=cap);
}
// Walk every preset, reject invalid input and check notes cannot become markup.
const field=i=>nodes.fields.children[i].querySelector('input');
const go=i=>nodes.items.children[i].fire();
let presets=0;
labs.forEach((lab,i)=>{
  go(i);
  assert.equal(nodes.topic.textContent,lab.title);
  assert.equal(nodes.memo.value,'');
  nodes.memo.value='Sample '+i+' <strong> &';nodes.memo.fire('input');
  assert.equal(nodes.printnote.textContent,nodes.memo.value);
  lab.examples.forEach(example=>{
    presets++;
    example.forEach((v,k)=>assert.equal(Number(field(k).value),v));
    nodes.calculate.fire();
    assert.equal(nodes.out.children[0].textContent,lab.run(example).action);
    nodes.example.fire();assert.equal(nodes.out.children.length,0);
  });
  lab.fields.forEach(([,low,high],j)=>{
    for(const bad of ['',String(low-1),String(high+1),'2.5','0x30','1e1']){
      field(j).value=bad;field(j).fire('input');nodes.calculate.fire();
      assert.equal(nodes.out.children.length,0);
      assert.ok(nodes.error.textContent);assert.equal(focused,field(j));
      nodes.reset.fire();
    }
  });
  field(0).fire('keydown',{key:'Enter'});
  assert.equal(nodes.out.children.length,3);
  nodes.print.fire();
});
labs.forEach((_,i)=>{
  go(i);
  assert.equal(nodes.memo.value,'Sample '+i+' <strong> &');
  assert.equal(nodes.out.children.length,3);
});
assert.equal(printed,7);
console.log(tested.join(' + ')+' = '+tested.reduce((a,b)=>a+b)+' cases. '+presets+' presets. Seven simulated print requests.');
