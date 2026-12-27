import {$,$$,btn,ic,esc,on,modal,copy,books,seg,run,go,save} from './core'
import {lessonById,cards} from './kb'
import {contextText,count} from './collection'
import './kimi.css'

export function kimiHelp(id){
 const l=lessonById(id)||lessonById('422'),c=cards[l.id]
 const key=books[l.book].short+' 第 '+l.ch+' 章 '+l.sec+'《'+l.title+'》'
 let intent='',mode=count()?'cart':'chapter'
 const starter=['比较水和氨的键角，解释为什么不能只按成键电子对的数量判断。','我把教案放在「教案」目录，文件名是「空间结构与极性.docx」。按里面的教学过程做一份 PPT，配上对应的教材原图和可旋转模型。','帮我查明课本里的值和公开实验数据为什么不同，并分别注明条件、精度和出处。']
 modal('用 Kimi 备课',`<div class="kIntro">
  <div class="col gap kExample">
   <h3>直接告诉 Kimi 你想讲什么</h3>
   <p>Kimi Work 和 Kimi Code 都可以参考五册教材，也可以查公开资料。把教学思路和版式要求写在这里，或直接告诉 Kimi。</p>
   <div class="kTopics">${seg([['chapter','本课'],['cart','素材夹 '+count()],['any','自由选题']],mode,'kScope')}</div>
   <div class="kRef"></div>
   <textarea rows="4" maxlength="2000" id="kIdea" aria-label="给 Kimi 的要求" placeholder="可选，写下教学思路或教案文件名。也可以直接在 Kimi 里说明。"></textarea>
   <div class="row between wrap gapSmall">${btn('kExample','Lightbulb','换个示例','ghost accent')+btn('copyKimi','Copy','复制给 Kimi','primary')}</div>
  </div>
  <div class="col gap kSide">
    <h3>连接与取材</h3>
    ${[['Terminal','首次使用','用有仓库读取权限的 GitHub 账号，把下方安装请求发给 Kimi。'],['BookOpenText','已安装','Code 可用 /mcp 检查 chemview。Work 由 Plugin Builder 登记，在「插件 → 个人」安装。'],['FolderOpen','用自己的教案','可直接交给 Kimi，也可把文档放在「教案」目录。导出文件保存在「备课素材」。'],['ShieldCheck','隐私','交给 Kimi 的材料可能发往模型服务。先移除学生信息。面向公共搜索时只用通用术语。']].map(([icon,title,t])=>`<div class="row gap"><i>${ic(icon)}</i><div><b>${title}</b><p>${t}</p></div></div>`).join('')}
    <div class="lessonSample">
     <b>样课　分子的空间结构与极性</b>
     <div class="row gapSmall wrap"><a class="btn chosen" href="examples/polarity.html" target="_blank" rel="noopener">${ic('Play')}试讲网页版</a><a class="btn" href="examples/preview.pdf" target="_blank" rel="noopener">预览 PPT</a></div>
     <div class="row gapSmall wrap"><a class="btn ghost accent" href="examples/plan.docx" download="空间结构与极性.docx">示例教案</a><a class="btn ghost accent" href="examples/powerpoint.zip" download="分子的空间结构与极性.zip">${ic('Download')}PPT 与演示包</a></div>
    </div>
    <div class="row gapSmall wrap">${btn('copyInstall','Link2','复制安装请求')+btn('personal','Notebook','个人资料')+btn('questionPreview','Book','题库计划','ghost')}</div>
  </div>
 </div>`,'bigmodal kimiInfo')
 let ex=-1
 const details=()=>mode==='cart'?contextText():mode==='chapter'?'当前课目为 '+key+'。可调用 chemview 的 get_lesson，id 为 '+l.id+'。按需要参考五册教材、模型与其他公开资料，分别注明出处。':'请按需参考化学视界的私有教材、模型及其他可靠资料，标明出处。'
 function set(k){
  mode=k
  $$('.kTopics button').forEach(b=>{b.classList.toggle('chosen',b.dataset.act==='kScope:'+mode);b.disabled=b.dataset.act==='kScope:cart'&&!count()})
  $('.kRef').innerHTML=mode==='chapter'?esc(key):mode==='cart'?`已收录 ${count()} 项，复制时会附上编号、备注与取材参数。${btn('showCart','FolderOpen','查看','ghost accent')}`:'跨册查询，不限定当前课目。'
 }
 set(mode)
 on({kScope:set, kExample:()=>{ex=(ex+1)%starter.length;$('#kIdea').value=starter[ex];set('any')},
 copyKimi:()=>{const t=$('#kIdea').value.trim();copy([t,details()].filter(Boolean).join('\n\n'))}})
}
on({copyInstall:()=>copy('请为当前用户安装并配置化学视界，按照仓库根目录 AGENTS.md 完成连接和验证。若在 Kimi Work，安装本机资源后用 Plugin Builder 登记当前系统的 Kimi-Work 个人插件，提醒我点击安装。\nhttps://github.com/Genius-Cai-wen-zheng/chemistry-vision'.replace('\\n','\n')),
 questionPreview:()=>modal('题库　·　后续计划',`<div class="prose"><h3>已预留个人题库目录</h3><p>本版先验证教材检索、演示和课件取材。题库功能尚未启用，放在题库目录里的内容也不会自动索引。</p><h3>下一阶段</h3><p>支持教师按来源、年级和用途分别积累试题，关联知识点与例题。给出主题后，可由 Kimi 选择旧题、提出新题，分开核对答案与解析，最终排版为可打印的试卷和教师稿。</p></div>`),
 personal:()=>go('personal')})
