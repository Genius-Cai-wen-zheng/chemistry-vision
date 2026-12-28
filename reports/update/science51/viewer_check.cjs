'use strict';
// Exercise only this archive's authored viewer script with a local DOM double.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const text = file => fs.readFileSync(__dirname+'/'+file,'utf8');
const js = html => html.split('<script>')[1].split('</script>')[0];
const html=text('index.html'), code=js(text('viewer.template'));
assert.equal(js(html),code);
class Element {
  constructor(tag){this.tag=tag;this.children=[];this.value=''}
  append(...items){this.children.push(...items)}
  replaceChildren(...items){this.children=items}
  scrollIntoView(){}
}
const els=Object.create(null);
for (const m of html.matchAll(/\bid="([a-z]+)"/gi)) els[m[1]]=new Element(m[1]);
const document={getElementById:key=>els[key],createElement:tag=>new Element(tag),createDocumentFragment:()=>new Element('frag')};
els.payload.textContent=html.match(/<script id="payload" type="application\/json">([\s\S]*?)<\/script>/)[1];
els.suite.value='project';
vm.runInNewContext(code,{document},{timeout:4000});
const show=(count,len)=>{if(count)assert.ok(els.count.textContent.endsWith('共 '+count+' 条'));assert.equal(els.results.children[0].children.length,len);console.log(els.suite.value,els.search.value,els.count.textContent)};
show(4113,30); assert(els.prev.disabled&&!els.next.disabled);
els.suite.value='baseline';els.suite.onchange();show(38,30);
els.next.onclick();show(38,8);assert(els.next.disabled&&!els.prev.disabled);
els.prev.onclick();show(38,30);
els.suite.value='models';els.suite.onchange();show(647,30);
els.search.value='lab/mol/C₆H₆';els.search.oninput();assert(els.results.children[0].children.length>0);
console.log(els.search.value,els.count.textContent);
els.search.value='不存在的匹配串###';els.search.oninput();show(0,0);
els.clear.onclick();show(4113,30);
