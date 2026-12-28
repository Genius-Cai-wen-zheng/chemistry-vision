from ray import *
def test():
 data=[json.loads(v) for v in (RUN/'trusted.jsonl').read_text().splitlines()[1:]]
 fits=json.loads((RUN/'trusted-fit.json').read_text())
 out=[]
 for row,fit in zip(data,fits):
  k=fit['key'];m=instance(k)
  if k not in ('mol/halogenS','mol/halogenR','mol/lacticR','mol/lacticS','mol/CO2','mol/C6H6','solid/ice-Ih','solid/quartz'):continue
  for d in ['front','side']:
   R=np.array(fit[d]['R']);pix=np.asarray(Image.open(RUN/row[d]['models'][0]['image']).convert('RGBA'))
   sc=fit['scale'];det=np.linalg.det(R);pred,_=compose(m,R,sc,pix.shape[:2]);rev,_=compose(m,np.diag([1.,1.,-1.])@R,sc,pix.shape[:2]);n=len(m['X'])
   ok=(pred!=rev)&(pred>=0)&(rev>=0)&(pred<n)&(rev<n)&(pix[:,:,3]>=128)
   rgb=np.array([[int(c[i:i+2],16) for i in [1,3,5]] for c in m['color']],dtype=float)
   a,b=rgb[pred[ok]],rgb[rev[ok]];p=pix[ok,:3].astype(float);pair=np.linalg.norm(a/np.linalg.norm(a,axis=1,keepdims=True)-b/np.linalg.norm(b,axis=1,keepdims=True),axis=1)>.15
   def cos(x,y):return np.sum(x*y,axis=1)/np.maximum(1,np.linalg.norm(x,axis=1)*np.linalg.norm(y,axis=1))
   left=cos(a[pair],p[pair]);right=cos(b[pair],p[pair]);pref=float((left>right).mean()) if len(left) else None
   early=(m['X'][[0,1,2]]-m['X'][3]) if k.startswith('mol/halogen') else None
   if early is not None:
    volume=[float(np.linalg.det(early)),float(np.linalg.det(early@R.T))]
   else:volume=None
   result=dict(k=k,ids=fit['ids'],d=d,det=det,volume=volume,opposing_pixels=len(left),near_agreement=pref,proper_cos=float(left.mean()) if len(left) else None,reflected_cos=float(right.mean()) if len(right) else None)
   out.append(result);print(result)
 (RUN/'occlusion.json').write_text(json.dumps(out,ensure_ascii=False,indent=1,default=float))
if __name__=='__main__':test()
