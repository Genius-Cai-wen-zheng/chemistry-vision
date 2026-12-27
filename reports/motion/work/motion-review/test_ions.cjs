const fs=require('fs'),assert=require('assert/strict'),{proposed,draw}=require('./ideal.cjs')
const before=fs.readFileSync('work/motion-review/original/apparatus.js','utf8')
const next=proposed(80,.82,.68)
function run(src,steps,check){
 const compute=new Function('left','right','t',
   'const clamp=(n,a,b)=>Math.min(b,Math.max(a,n)),text=()=>"",hide=false,names=[0,1,2,3],ks=names,$=()=>({}),p=[],token=(x,y,k)=>p.push([x,y,k]);\n'+draw(src)+';return {p,settled}')
 const rows=[]
 for(let L=1;L<=5;L++)for(let R=1;R<=5;R++){
   let last,peak=0,accel=0,min=1000,previous,at,settled=0
   for(let j=0;j<=steps;j++){
     let sample=compute(L,R,j/steps)
     const p=sample.p,amt=Math.min(L,R)
     assert.equal(p.length,2*(L+R))
     assert(sample.settled>=settled&&sample.settled<=amt)
     settled=sample.settled
     assert.equal((L-settled)+R-L-(R-settled),0)
     assert.deepEqual(p.map(x=>x[2]),[...[...Array(L)].map(()=>0),...[...Array(L)].map(()=>1),...[...Array(R)].map(()=>2),...[...Array(R)].map(()=>3)])
     for(let i=0;i<p.length;i++){
       const [x,y,k]=p[i]
       assert(x>=67&&x<=723&&y>=82&&y<=356)
       for(let q=0;q<i;q++)min=Math.min(min,Math.hypot(p[q][0]-x,p[q][1]-y))
       if(last){
         const dx=x-last[i][0],dy=y-last[i][1]
         const d=Math.hypot(dx,dy)
         if(d>peak){peak=d;at=[j-1,j,i,last[i],p[i]]}
         if(previous)accel=Math.max(accel,Math.hypot(dx-last[i][0]+previous[i][0],dy-last[i][1]+previous[i][1]))
       }
     }
     if(!j)assert.equal(settled,0)
     if(j===steps){
       assert.equal(settled,amt)
       for(let h=0;h<amt;h++)for(let d=0;d<2;d++){
         const x=395+(h-(amt-1)/2)*49,y=291+49*d
         const item=p.filter(z=>Math.hypot(z[0]-x,z[1]-y)<1e-6)
         assert.equal(item.length,1)
         assert.equal(item[0][2],(h+d)%2?3:0)
       }
     }
     previous=last;last=p
   }
   if(check){
     assert(min>48.99)
     assert(peak*steps<1000)
     assert(accel*steps*steps<9000)
   }
   rows.push({L,R,min,peak,accel,at})
 }
 return rows
}
const final=process.argv.includes('--final')?fs.readFileSync('src/apparatus.js','utf8'):next
const original=run(before,168,false),at24=run(final,168,true),at60=run(final,420,true),dense=run(final,2000,true),controls=run(final,100,true)
for(const [key,rows] of Object.entries({original,at24,at60,dense,controls}))console.log(key,'cases',rows.length,'max',Math.max(...rows.map(row=>row.peak)),'min sep',Math.min(...rows.map(row=>row.min)),'4+4',rows.find(r=>r.L===4&&r.R===4).peak)
fs.writeFileSync('work/motion-review/ion-path-results.json',JSON.stringify({original,at24,at60,dense,controls},null,2))
if(!process.argv.includes('--final'))fs.writeFileSync('work/motion-review/apparatus-candidate.js',final)
