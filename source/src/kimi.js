import {btn,ic,on,modal,copy} from './core'
import {mediaArtwork} from './stock'
import './kimi.css'

// The only message we prepare for the user is the one-time install request.
// Teaching requirements and revision requests stay in the Kimi conversation.
const install='请为当前用户安装化学视界，先读仓库根目录 AGENTS.md，保留现有配置。若当前是 Kimi Work，使用 --work-only，并通过 Plugin Builder 登记本机插件。请验证教材检索、原图和水分子模型，说明实际连接结果。\nhttps://github.com/Genius-Cai-wen-zheng/chemistry-vision'

export function kimiHelp(){
 modal('分子的空间结构与极性',`<div class="lessonSample">
   <section class="sampleLead">
     <div class="col gap">
       <b>选择性必修 2　·　样课 12 页　·　35 分钟</b>
       <h3>转动甲烷，键角会变吗？</h3>
       <p>第 4 页点「打开三维测量」，再点「测量」。依次选氢、碳和另一个氢，转动模型后再读一次。</p>
       <div class="row gapSmall wrap">
         <a class="btn primary" href="examples/polarity.html" target="_blank" rel="noopener">${ic('Play')}试讲网页版</a>
         <a class="btn" href="examples/preview.pdf" target="_blank" rel="noopener">${ic('Presentation')}预览 PPT</a>
       </div>
     </div>
     <a class="btn sampleModel" href="examples/polarity.html#p4" target="_blank" rel="noopener">
       <img src="${mediaArtwork('lab/mol/CH4')}" alt="甲烷球棍模型">
       <span>${ic('Move3d')} 从第 4 页试讲</span>
     </a>
   </section>
   <a class="btn sampleFile" href="examples/plan.docx" download="空间结构与极性.docx">
     ${ic('FileText')}<span class="col flex">示例教案<small>DOCX　·　教学步骤与讲解要点</small></span>${ic('Download')}
   </a>
   <a class="btn sampleFile" href="examples/powerpoint.zip" download="分子的空间结构与极性.zip">
     ${ic('Presentation')}<span class="col flex">PPT 与演示包<small>ZIP　·　完整解压后打开 PPTX</small></span>${ic('Download')}
   </a>
 </div>
 <section class="sampleInstall row wrap gap">
   <div class="flex"><h3>Kimi Code 与 Kimi Work</h3>
     <p>备课和改稿直接在 Kimi 中沟通。安装需有仓库读取权限。</p>
   </div>
   <div class="row wrap gapSmall">
     ${btn('copyInstall','Link2','复制安装请求')+btn('questionPreview','Book','题库计划','ghost')}
   </div>
 </section>`,'bigmodal kimiInfo')
}
on({copyInstall:()=>copy(install),
 questionPreview:()=>modal('题库　·　后续计划',`<div class="prose"><h3>已预留个人题库目录</h3><p>本版先验证教材检索、演示和课件取材。题库功能尚未启用，放在题库目录里的内容也不会自动索引。</p><h3>下一阶段</h3><p>支持教师按来源、年级和用途分别积累试题，关联知识点与例题。给出主题后，可由 Kimi 选择旧题、提出新题，分开核对答案与解析，最终排版为可打印的试卷和教师稿。</p></div>`)
})
