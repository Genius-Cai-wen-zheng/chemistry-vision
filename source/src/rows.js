import tables from '../tools/tables.json'
import {$,esc,btn,ic,seg,modal,copy,save,on} from './core'
import {label} from './refs'

export const tabular=key=>tables[key]
export const tableWords=key=>{
 const t=tables[key]
 return t?[...t.columns,...t.rows.flat()].join('|'):''
}
function cell(s){
 const x=String(s).replace(/[\r\t\n]/g,' ')
 const text=x.trim()
 return /^[=+@-]/.test(text)&&!/^[-+](?:\d+(?:\.\d*)?|\.\d+)$/.test(text)?"'"+x:x
}
export function showRows(f,back,other,select){
 const {columns,rows,notes,mode}=tables[f.code]
 const loc=label(f.page.b,f.page.num)
 const tsv=[columns,...rows].map(row=>row.map(cell).join('\t')).join('\r\n')+'\r\n'
 const warn=mode==='图文对照'?'图形或结构简式已简写。请对照原图使用。':'按教材原值整理，保留原图备查。'
 const footer=`<div class="row between wrap gapSmall">
   <div class="row gapSmall wrap">${btn('rowBack','Image','原图')+(other?btn('rowNext','ArrowLeftRight',other.kind==='续表'?'查看续表':'表格上页'):'')}</div><div class="row gapSmall wrap">
   ${btn('saveRows','Download','下载 TSV')+btn('copyRows','Copy','复制表格')+btn('addRows','Plus','加入素材夹','primary')}</div>
 </div>`
 modal(f.name+'　'+f.caption,`<div class="rowWrap col flex gap">
 <div class="row gapSmall wrap between"><b class="accent">${loc}　·　${rows.length} 行 × ${columns.length} 列</b><small>${warn}</small></div>
 <div class="scroll rowData flex"><table>
 <thead><tr>${columns.map(x=>'<th scope="col">'+esc(x)+'</th>').join('')}</tr></thead>
 <tbody>${rows.map(row=>`<tr>${row.map((x,i)=>`<td>${esc(x)}</td>`).join('')}</tr>`).join('')}</tbody>
 </table></div>
 <div class="tableHints scroll">${notes.map(n=>`<p>${esc(n)}</p>`).join('')}<small>导入表格软件时选择 UTF-8 和文本列，可保留正负号与小数位。复制时只取表头和各行。</small></div>
 ${footer}
 </div>`,'plateViewer rowViewer')
 on({rowBack:()=>back(f),rowNext:()=>back(other),copyRows:()=>copy(tsv),saveRows:()=>save(f.code+' '+f.name+'.tsv','\ufeff'+tsv,'text/tab-separated-values;charset=utf-8'),addRows:()=>select(f)})
}
