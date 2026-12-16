/* Local controller tests. Requires Node 18+ and this project's trusted HTML.
   No browser APIs beyond the small doubles below. No DOM or CSS emulation. */
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const html = fs.readFileSync(path.join(__dirname, 'Decision_Room.html'), 'utf8');
const data = html.match(/id="cases">([^<]+)<\/script>/)[1];
const script = html.match(/<script>([\s\S]+?)<\/script>/)[1];
const items = JSON.parse(data);
const links = [], listeners = {};
let confirmed = true, printCount = 0, resets = 0;
const view = {innerHTML:'', focus(){}, addEventListener(k, f){listeners[k]=f;}};
const home = {addEventListener(k,f){listeners.home=f;}};
const document = {
  getElementById: id => ({view,home,cases:{textContent:data},status:{}})[id],
  createElement: tag => ({click(){links.push(this.download);}, remove(){}}),
  body:{appendChild(){}}
};
const window = {scrollTo(){},confirm(){return confirmed;},print(){printCount++;}};
const box = {document,window,Blob,URL,setTimeout:f=>f()};
vm.runInNewContext(script+'\nthis.model = {state,summary,esc};',box,{timeout:2000});
const {state,esc,summary} = box.model;
const click = go=>listeners.click({target:{closest(){return {dataset:{go}};}}});
const note = (index,value)=>listeners.input({target:{id:'note',value,dataset:{index}}});
const shown = t=>assert.ok(view.innerHTML.includes(esc(t)),t);
const hidden = t=>assert.ok(!view.innerHTML.includes(esc(t)),t);
let paths = 0;
items.forEach((v,i)=>{
  for(let a=0;a<3;a++) for(let b=0;b<3;b++){
    shown(v.title);click('case-'+i);shown(v.mandate);hidden(v.change);hidden(v.minute);
    v.voices.forEach(p=>shown(p[1]));
    note(0,'<fiction> & "quotes"');click('choose-'+a);
    shown(v.first[a][1]);shown(v.change);hidden(v.minute);
    note(1,'Second reason');click('choose-'+b);shown(v.second[b][1]);hidden(v.minute);
    note(2,'Chair to check tomorrow.');click('finish');
    shown(v.minute);shown(v.dissent);shown(v.transfer);shown(v.answer);
    assert.ok(!view.innerHTML.includes('<fiction>'));
    assert.ok(summary(v).includes('<fiction> & "quotes"'));
    click('revise');shown('Chair to check tomorrow.');note(2,'Review today.');click('finish');
    shown('Review today.');click('print');click('download');
    assert.equal(links.at(-1),v.id+'-committee-record.txt');
    confirmed=false;listeners.home();shown(v.minute);confirmed=true;click('restart');
    assert.equal(state.notes.join(''),'');assert.equal(state.answers.length,0);resets++;
    listeners.home();assert.equal(state.active,-1);paths++;
  }
});
assert.equal(paths,108);assert.equal(printCount,108);assert.equal(state.finished.size,12);
assert.equal(resets,108);assert.equal(links.length,108);
console.log('108 paths passed, including notes, revision, cancel, reset, print and download requests.');
