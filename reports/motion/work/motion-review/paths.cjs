const fs=require('fs')
const raw=fs.readFileSync('src/apparatus.js','utf8').split('export function precip')[1].split('function draw(){')[1].split('function reset()')[0].trimEnd().slice(0,-1)
function construct(draw){
 return new Function('left','right','t',
   'const clamp=(n,a,b)=>Math.min(b,Math.max(a,n)),text=()=>"",hide=false,names=[0,1,2,3],ks=names,$=()=>({}),pos=[],token=(x,y,k)=>pos.push([x,y,k]);\n'+draw+';return pos')
}
function test(draw,N=168,detail=false){
 const get=construct(draw)
 let global=0,worst,min=1e4,near,acc=0,jerk,stats=[]
 for(let l=1;l<=5;l++)for(let r=1;r<=5;r++){
   let last=null,speed=null,max=0,a=0,minR=1000,prev=null
   for(let i=0;i<=N;i++){
     const p=get(l,r,i/N)
     for(let j=0;j<p.length;j++){
       const [x,y]=p[j]
       for(let k=0;k<j;k++){
          let d=Math.hypot(p[k][0]-x,p[k][1]-y)
          if(d<minR)minR=d
          if(d<min)min=d,near=[l,r,i,j,k]
       }
       if(last){
         let dx=x-last[j][0],dy=y-last[j][1],v=Math.hypot(dx,dy)
         if(v>max)max=v
         if(v>global){global=v;worst=[l,r,i,j,last[j],p[j]]}
         if(prev){
           let aa=Math.hypot(dx-last[j][0]+prev[j][0],dy-last[j][1]+prev[j][1])
           if(aa>a)a=aa
           if(aa>acc)acc=aa,jerk=[l,r,i,j]
         }
       }
     }
     prev=last;last=p
   }
   stats.push([l,r,max,a,minR].map(q=>+q.toFixed(3)))
 }
 if(detail)console.log(stats)
 return {peak:global,where:worst,acc,jerk,min,near}
}
function vary(s,amplitude,contract,source=raw){
 return source.replace('/2)*54;py=k===0?', '/2)*'+s+';py=k===0?')
 .replace('x+=(tx-x)*z;y+=(ty-y)*z', 'x+=(tx-x)*('+contract+');y+=(ty-y)*z; if(j%2)x+=(k===0?1:-1)*'+amplitude+'*Math.sin(Math.PI*z)')
}
if(require.main===module){
 console.log('baseline',test(raw,168,true))
 const versions=[[84,29,'z'],[84,29,'z*z'],[90,28,'z*z'],[80,26,'z*z*z']]
 for(const [s,a,c] of versions)console.log([s,a,c],test(vary(s,a,c),168,true))
}
module.exports={raw,test,vary,construct}
