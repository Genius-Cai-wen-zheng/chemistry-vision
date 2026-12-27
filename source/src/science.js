// NIST Chemistry WebBook SRD 69, Chase 1998. Terms A..G in SI; standard state 1 bar.
// 500–900 K lies in all three ranges. Formation enthalpy at 298.15 K
// cancels the -H term in the Shomate expression for H(T) - H(298).
const NH3=[19.99563,49.77119,-15.37599,1.921168,.189174,-53.30667,203.8591]
const N2=[19.50583,19.88705,-8.598535,1.369784,.527601,-4.935202,212.39]
const H2=[33.066178,-11.363417,11.432816,-2.772874,-.158558,-9.980797,172.707974]
function gibbs(T,[a,b,c,d,e,f,g]){
 const t=T/1000,H=a*t+b*t*t/2+c*t**3/3+d*t**4/4-e/t+f,S=a*Math.log(t)+b*t+c*t*t/2+d*t**3/3-e/(2*t*t)+g
 return H*1000-S*T
}
export function kp(T){return Math.exp(-(2*gibbs(T,NH3)-gibbs(T,N2)-3*gibbs(T,H2))/(8.314462618*T))}
export function composition(x,H,removed=0){
 let n=1-x,h=H-3*x,a=2*x-removed,total=n+h+a
 return {n,h,a,total,frac:a/total}
}
export function equilibrium(T,P,H,removed=0){
 const K=kp(T)
 let lo=removed/2,hi=Math.min(1,H/3)
 for(let i=0;i<70;i++){
  const mid=(lo+hi)/2,{n,h,a,total}=composition(mid,H,removed)
  if(a*a*total*total>K*n*h**3*P*P)hi=mid;else lo=mid
 }
 return (lo+hi)/2
}
export function titration(volume,ac=.094,base=.100,V=25){
 // D = [H+] - [OH-]. The two branches avoid cancellation.
 const D=(ac*V-base*volume)/(V+volume),Kw=1e-14
 const hydrogen=D>=0?(D+Math.hypot(D,2e-7))/2:2*Kw/(Math.hypot(D,2e-7)-D)
 return -Math.log10(hydrogen)
}
