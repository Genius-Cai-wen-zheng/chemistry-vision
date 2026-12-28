"""Recheck the teacher's instructions on changing tabs and viewing the references."""
from state import *
from browser_local import local_page,expect

def check(p,out):
    _,app,seed=setup(p)
    who=read(p.folder/'reviews.json')['demos/ions']['child']
    record=read(p.area/'个人资料'/(who+'.json'))
    before=tree(p.area/'个人资料')
    paper=record['input']
    expect.set_options(timeout=90000)
    tabs=[]
    def activate(kind,caption):
        button=page.locator('[data-act="mineTab:'+kind+'"]')
        expect(button).to_have_text(caption)
        button.click()
        page.mouse.move(15,130)
        expect(page.locator('.mineDetails .seg button.chosen')).to_have_text(caption)
        button.evaluate("""async b=>{
            await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
            await Promise.all(b.parentElement.getAnimations({subtree:true}).map(x=>x.finished))
        }""")
        print('Tab active',caption,flush=True)
    def capture(name,caption):
        f=out.parent/name
        page.screenshot(path=f)
        tabs.append(dict(button=caption,text=info.inner_text(),screen=name,screenSha256=sha(f)))
    with local_page(p,personal=True) as (page,version,denied):
        page.locator('[data-act="mineScope:all"]').click()
        page.locator('[data-act="mineOpen:'+who+'"]').click()
        expect(page.locator('.mineLead h2')).to_have_text(paper['content']['title'])
        expect(page.locator('.mineLead .mineMark')).to_have_text('已选用')
        expect(page.locator('.mineLead .mineChange')).to_have_text('内容有改动')
        info=page.locator('#mineInfo')
        activate('diff','版本')
        for term in ('当前排版','上版排版','当前内容','上版内容','两版对照'):
            expect(info).to_contain_text(term)
        assert info.inner_text().count(paper['content']['summary'])==2
        capture('version-view.png','版本')
        page.locator('[data-act="mineCompare"]').click()
        parts=page.locator('.mineCompare section')
        expect(parts).to_have_count(2)
        for item in parts.all():
            expect(item).to_contain_text(paper['content']['summary'])
            item.locator('img').evaluate('(im)=>im.decode()')
        page.get_by_role('button',name='回到当前版',exact=True).click()
        expect(page.locator('#modal')).to_be_hidden()
        expect(parts.first).to_be_hidden()
        activate('refs','依据')
        links=info.locator('.mineRef')
        expect(links).to_have_count(len(paper['evidence']))
        for link,proof in zip(links.all(),paper['evidence'],strict=True):
            for key in ['ref','title','finding','locator']:expect(link).to_contain_text(proof[key])
            expect(link).to_contain_text('查看原件')
        capture('reference-view.png','依据')
        assert not denied
    assert retained(p,seed)
    assert tree(p.area/'个人资料')==before
    save(out,dict(manifest=NEW,build=app.name,browser=version,id=who,refs=[q['ref'] for q in paper['evidence']],
                  tabs=tabs,sequence=['版本','两版对照','回到当前版','依据'],bothPreviewsDecoded=True,
                  externalRequests=denied,noPersonalChanges=True))

if __name__=='__main__':
    signal.alarm(420)
    check(*evidence_args())
