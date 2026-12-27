"""Use actual text, click and rendered readouts. Run with the development app served on URL."""
import json
from tools.screens import *
out=Path('work/board-qa')
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=launch(pw,False)
 p=page(b,1366,768)
 err=[]
 p.on('pageerror',lambda x:err.append(str(x)))
 p.goto(url+'#board')
 def tap(k):p.locator('[data-act="'+k+'"]').first.tap()
 for w,h in [(1024,600),(1366,768),(1920,1080)]:
  p.set_viewport_size({'width':w,'height':h})
  def enter(eq):
   p.fill('#eq',eq)
   tap('bCheck')
   assert p.locator('#eq').input_value()==eq
  enter('CaCO₃ + H⁺ → Ca²⁺ + CO₂↑ + H₂O')
  assert p.locator('.mismatch td:first-child').all_inner_texts()==['H','电荷']
  assert not p.locator('main').get_attribute('data-visual')
  p.screenshot(path=out/f'{w}-input.png')
  tap('solve')
  assert '2H⁺' in p.inner_text('.bigEq') and '1 ∶ 2 ∶ 1 ∶ 1 ∶ 1' in p.inner_text('.chalkTip')
  tap('bstep:2')
  assert p.locator('.mismatch').count()==0
  enter('Ag⁺ + Cl⁻ → AgCl⁺')
  assert p.locator('.mismatch td:first-child').all_inner_texts()==['电荷']
  enter('H⁺ + OH⁻ → H₂O')
  assert '元素与总电荷守恒' in p.inner_text('.condition')
  enter('0H2 + O2 = H2O')
  assert '正整数' in p.inner_text('.err')
  enter('4H2 + 2O2 = 4H2O')
  assert '4H₂O' in p.inner_text('.bigEq')
  assert p.evaluate("Array.from(document.querySelectorAll('.boardEntry button,.black button')).every(b=>b.clientWidth>=42&&b.clientHeight>=42)")
  p.screenshot(path=out/f'{w}-valid.png')
  tap('useEq:2')
  assert p.locator('.blackInner.written').count()==0
  print(w,h,'OK',flush=True)
 assert not err,err
 b.close()
