// Original coefficients should survive a check, independent of solving the skeleton.
const {buildSync}=require('esbuild'), assert=require('node:assert/strict')
buildSync({entryPoints:['src/balance.js'],bundle:true,platform:'node',outfile:'work/build/audit-board.cjs'})
const {samples,checkWritten:check,balance}=require('../work/build/audit-board.cjs')
const ok=[
 'H⁺ + OH⁻ → H₂O','Ag⁺ + Cl⁻ → AgCl↓','CaCO₃ + 2H⁺ → Ca²⁺ + CO₂↑ + H₂O',
 '4H2 + 2O2 = 4H2O', 'Fe^3+ + e^- = Fe^2+', 'Ag^+(aq) + Cl^-(aq) -> AgCl(s)',
 '2H₂¹⁸O → 2H₂ + ¹⁸O₂','CuSO4·5H2O = CuSO4 + 5H2O',
 '2NO2(g) ⇌ N2O4(g)','C2H5Br + KOH = C2H4 + KBr + H2O',
 'H2(g) + I2(g) ⇌ 2HI(g)','Cu + 2Ag^+ = Cu^2+ + 2Ag'
]
for(const eq of ok)assert.deepEqual(check(eq).issues,[],eq)
const counts=[
 ['CaCO₃ + H⁺ → Ca²⁺ + CO₂↑ + H₂O',['H','电荷']],
 ['Ag⁺ + Cl⁻ → AgCl⁺',['电荷']],
 ['H⁺ + OH⁻ → H₂O₂',['O']],
 ['H⁺ + OH⁻ + OH⁻ → H₂O',['O','H','电荷']],
 ['H₂ + O₂ → H₂O',['O']],
 ['Fe^2+ → Fe^3+',['电荷']],
 ['¹⁸O2 + 2H2 = 2H₂O',['O','¹⁸O']],
 ['Na + H2O = H2',['Na','H','O'].filter(x=>x!=='H')]
]
for(const [eq,extra] of counts)assert.deepEqual(check(eq).issues.sort(),extra.sort(),eq)
const malformed=['','H2→','0H2 + O2 = H2O','H2 = H2','Na + Cl2 = Cl2 + Na','OH↑ = O + H','Xx2 → 2Xx','999999Na→Na', '0.5O2 + H2 -> H2O','H2O + → H2O']
for(const eq of malformed)assert.throws(()=>check(eq),Error,eq)
assert.deepEqual(check(ok[3]).coeffs,[4,2,4])
assert.deepEqual(balance(ok[3]).coeffs,[2,1,2])
for(const [,input] of samples){
 const {result}=balance(input)
 assert.deepEqual(check(result).issues,[],result)
 assert.equal(balance(result).result,result)
}
console.log({correct:ok.length,unbalanced:counts.length,rejected:malformed.length,solvedAndRechecked:samples.length})
