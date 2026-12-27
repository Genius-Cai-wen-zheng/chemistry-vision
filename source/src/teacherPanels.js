// Textbook panels. A diagram explains the evidence. The "三维"
// button opens the companion geometry without disturbing the teaching step.
import {registerPanel,frame,group,txt,lines,rect,circle,path,line,arrow,pill,disc,strip,each,
 ink,muted,edge,pale,white,jade,mint,blue,ice,plum,lilac,amber,sand,colors,fills} from './extraHistory'
export function chapterPanels(){
const extras=[]
function exhibit(slug,lesson,index,page,name,keywords,tip,tabs,build,also=[]){
 const labels=tabs.split(' ')
 registerPanel({slug,name,page,lesson,keywords,tip,also,groups:[group('观察与论证',labels,labels.length===3?3:2)],
  scene(i){
   const [title,art,stats,caption,ask,note,source,ref]=build(i)
   return frame(title,source||'教材研读',art+strip(labels,i,277,70,21),stats,caption,ask,note,ref||page)
  }
 },extras)
}
return {extras,exhibit}
}
// Figures are flat counting aids or data charts. They do not encode positions
// of atoms except where the projection and coordinate system are stated.
const three=(labels,values)=>labels.split(' ').map((label,i)=>[label,values[i]])
const top=(label,s,idx=0)=>rect(9,7,762,61,fills[idx])+txt(30,38,label,colors[idx],22,670,'start')+txt(749,38,s,ink,22,630,'end')
const two=(a,b,x,y,k=0)=>rect(x-162,y-48,324,96,fills[k],15)+txt(x,y-16,a,colors[k],22,670)+txt(x,y+22,b,ink,21)
const twin=(a,b,t)=>two(...a,184,87,1)+two(...b,596,87,0)+txt(390,86,'与',muted,22)+rect(12,167,756,57,pale)+txt(390,196,t,ink,22,640)
const process=(a,b,c)=>[a,b,c].map(([name,value],j)=>{
 const x=125+265*j
 return rect(x-113,55,226,139,fills[j])+disc(x,50,24,j+1,colors[j],21)+txt(x,110,name,colors[j],22,670)+txt(x,155,value,ink,21)+
  (j<2?arrow(x+117,128,x+146,128,muted,3):'')
}).join('')
const listLine=(y,label,value,k=0)=>rect(18,y-27,745,54,fills[k],11)+txt(45,y,label,colors[k],22,650,'start')+txt(735,y,value,ink,22,610,'end')

export {three,top,two,twin,process,listLine}
