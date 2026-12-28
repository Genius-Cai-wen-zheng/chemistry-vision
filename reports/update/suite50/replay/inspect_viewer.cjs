'use strict';
// Check authored local report bindings using simple in-memory elements, without a browser.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
const folder=path.resolve(process.argv[2]||path.join(__dirname,'..'));
const load=id=>fs.readFileSync(path.join(folder,id),'utf8');
const html=load('index.html'),str=load('records.js'),m='window.recordsArchive=';
assert(str.startsWith(m)&&str.endsWith(';\n'));
const data=JSON.parse(str.slice(m.length,-2)),ui=html.split('<script>')[1].split('</script>')[0];
class Element {
 constructor(tag){this.tag=tag;this.children=[];this.value='';this.style={};this.textContent='';this.attributes={}}
 setAttribute(k,v){this.attributes[k]=v}
 get firstElementChild(){return this.children[0]}
 append(...v){this.children.push(...v)}
 click(){if(this.onclick)this.onclick()}
 replaceChildren(...v){this.children=v}
 all(){return this.textContent+' '+this.children.map(v=>v.all()).join(' ')}
 scrollIntoView(){}
}
class Option extends Element { constructor(title,k){super('option');this.value=k;this.textContent=title}}
const nodes={};
for(const match of html.matchAll(/\bid="([a-z]+)"/gi)) nodes[match[1]]=new Element(match[1]);
const document={getElementById:id=>nodes[id],createElement:n=>new Element(n)};
vm.runInNewContext(ui,{window:{recordsArchive:data},document,Option,innerWidth:1024,setTimeout:cb=>cb(),clearTimeout(){ }},{timeout:30000});
const e=nodes, click=i=>e.tabs.children[i].click();
assert.equal(e.tabs.children.length,5);
const expected=[v=>v.type==='项目',v=>['基准','附加反例'].includes(v.type),v=>!!v.history,v=>v.type==='模拟性能',v=>v.type==='现场'];
for(const [i,test]of expected.entries()){
 click(i);const count=data.records.filter(test).length;
 assert.equal(e.count.textContent,count+' 条');assert.equal(e.results.children.filter(k=>k.tag==='button').length,Math.min(36,count));
 console.log(e.tabtitle.textContent,count);
 if(count>36){e.next.click();assert(e.page.textContent.startsWith('2 / '));e.prev.click();assert(e.page.textContent.startsWith('1 / '))}
}
click(0);assert.equal(e.gases.children.length,6);
for(const b of e.gases.children.slice(1)){b.click();assert(e.detail.all().includes(e.search.value));assert(e.detail.all().includes('Å'));console.log(b.textContent,'可直达')}
e.type.value='';e.search.value='lab/mol/C₆H₆';e.search.oninput();assert(e.results.children.length);
e.search.value='独立检查找不到的字符串';e.search.oninput();assert.equal(e.count.textContent,'0 条');
click(0);e.priority.value='P1';e.priority.onchange();
assert.equal(e.count.textContent,data.records.filter(v=>v.type==='项目'&&v.severity==='P1').length+' 条');
console.log('核对本地检索、跳页和筛选，未启动浏览器。');
