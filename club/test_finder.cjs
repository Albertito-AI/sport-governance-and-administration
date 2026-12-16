/* Exercise the actual controller with small element doubles. No external packages. */
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'Club_finder.html'),'utf8');
assert.ok(html.includes("default-src 'none'"));
assert.doesNotMatch(html,/\b(?:src|action|srcset)\s*=|\b(?:fetch|XMLHttpRequest|localStorage|sessionStorage|WebSocket|sendBeacon|innerHTML|eval)\b/);
let printed=0, focused='';
function make(tag){
  const events={};
  let text='';
  return {tag,children:[],value:'',hidden:false,disabled:false,
    get textContent(){return text;},
    set textContent(value){text=value;this.children=[];},
    setAttribute(k,v){this[k]=v;},
    addEventListener(k,f){events[k]=f;},
    fire(k='click'){if(!this.disabled) events[k]();},
    append(...kids){this.children.push(...kids);},
    focus(){focused=this;}
  };
}
const els={};
for(const [,tag,id,attrs] of html.matchAll(/<(\w+)\b[^>]*?\sid="([^"]+)"([^>]*)>/g)){
  assert.ok(!els[id],id);
  els[id]=make(tag);
  els[id].hidden=attrs.includes('hidden');
}
const {q,group,role,time,cards,reset,none,total,list,clear,inventory}=els;
els.data.textContent=html.match(/id="data">([\s\S]+?)<\/script>/)[1];
const library=JSON.parse(els.data.textContent);
const document={getElementById:id=>els[id],createElement:make};
const script=html.match(/<script id="planner">([\s\S]+?)<\/script>/)[1];
vm.runInNewContext(script,{document,window:{print(){printed++;}}},{timeout:2000});
const all=cards.children;
const shown=()=>all.filter(c=>!c.hidden);
const press=i=>all[i].children.at(-1).fire();
const change=(el,v)=>{el.value=v;el.fire(el===q?'input':'change');};
assert.equal(shown().length,60);
assert.equal(inventory.children.length,16);
for(const id of ['find','matches','agenda','toolnav','tools']) assert.equal(els[id].hidden,false);
assert.equal(els.print.disabled,true);
let filters=0;
for(const g of ['',...Object.keys(library.groups)]){
  change(group,g);
  for(const r of ['',...library.roles]){
    change(role,r);
    for(const t of ['',25,30,40,45,50,60,75,90]){
      change(time,String(t));
      const expected=library.rows.filter(row=>(!g||row.group===g)&&(!r||row.roles.includes(r))&&(!t||row.minutes<=t));
      assert.deepEqual(shown().map(c=>c.children[1].children[0].textContent.slice(0,3)),expected.map(row=>row.code));
      assert.equal(none.hidden,expected.length>0);
      filters++;
    }
  }
}
reset.fire();
assert.equal(focused,q);
assert.equal(filters,576);
assert.deepEqual(time.children.map(o=>o.value),['25','30','40','45','50','60','75','90']);
for(const [i,row] of library.rows.entries()){
  change(q,row.code.toLowerCase());
  assert.equal(shown().length,1);
  const link=shown()[0].children[1].children[0];
  assert.equal(link.href,i<4?'#'+row.code:library.base+row.path);
}
for(const [text,code] of [['PHOTO consent','W03'],['hall handover','W01'],['T03 KIT','W02'],
                            ['cricket olympics','I01'],['rugby host','I02'],['court retention','W04'],
                            ['corruption pool','E01'],['paddler conflict','E02'],
                            ['runner exploitation','E03'],['whistleblowing','E04'],
                            ['political veto','E05'],['swimmer apology','E06'],
                            ['hybrid room','H03']]){
  change(q,text);
  assert.equal(shown().length,1,text);
  assert.equal(shown()[0].children[1].children[0].textContent.slice(0,3),code);
}
change(q,'notarealclubactivity');
assert.equal(none.hidden,false);
reset.fire();
let pairs=0;
for(let i=0;i<60;i++){
  const left=library.rows[i];
  press(i);
  assert.equal(total.textContent,left.minutes+' minutes · '+left.code);
  for(let j=i+1;j<60;j++){
    press(j);
    const right=library.rows[j];
    assert.equal(list.children.length,2);
    assert.equal(total.textContent,(left.minutes+right.minutes+5)+' minutes · '+left.code+' + '+right.code);
    assert.equal(all.filter(c=>c.children.at(-1).disabled).length,58);
    press(j); pairs++;
  }
  press(i);
  assert.equal(list.children.length,0);
}
assert.equal(pairs,1770);
press(library.rows.findIndex(r=>r.code==='E03'));press(library.rows.findIndex(r=>r.code==='H03'));
assert.equal(total.textContent,'105 minutes · E03 + H03');
clear.fire();
press(1);press(3);press(4);
change(group,'A');
assert.equal(shown().length,7);
assert.equal(total.textContent,'55 minutes · W02 + W04');
els.print.fire();
assert.equal(printed,1);
reset.fire();
assert.equal(list.children.length,2);
clear.fire();
assert.equal(els.print.disabled,true);
assert.equal(list.children.length,0);
assert.equal(shown().length,60);
console.log(filters+' combined filters, 60 code searches, '+pairs+' unique pairs, limits, reset and print dispatch passed.');
