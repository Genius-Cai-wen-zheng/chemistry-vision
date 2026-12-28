package main

import (
	"encoding/json"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"unicode/utf8"
)

// The client uses this expression before starting the local recognizer. No wildcard
// command, no user text in a shell argument. The second pass applies course scope.
const hookPrefilter = `化学|[A-Z][a-z]?[(（](?:OH|NO|CO|SO|PO|HC|Cl|Mn|NH)|化學|[氢氦锂铍硼碳氮氧氟氖钠镁铝硅磷硫氯氩钾钙铜铁银锌溴碘锰钡铵氨苯钝酚酯烷烯炔醇醛醚烃酰醋氰腈皂肽羧醣糖羟酸碱盐焓熵晶熔沸醌卤胶肟硝汞羰酮萃滴砷氘铬酶脂聚键焰锈胺萘]|\b[A-Z][a-z]?[A-Z₀-₉0-9⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻+−^-]|\bpH|Ksp|Kw|Ka|Kb|[σπ]键|sp[23²³]|[Vv][Ss][Ee][Pp][Rr]|[Cc]hem|[Bb][1-5]-[PpDd]|原子|离子|电子|光谱|分子|单质|化合|现象|有机|无机|物质|反应|溶液|电解|电离|配平|物料守恒|电极|杂化|实验|沉淀|电负性|试剂|滴定|元素|催化|结构式|浓度|高分子|蒸馏|盖斯|溶度|平衡|摩尔|勒夏|吸附|活化能|同位素|核素|比色|气体|物性|性质|解离|气态|固态|价层|配位|主族|异构|对映|化合价|蒿素|取代|官能团|质子|电子式|阿伏|分液|容量瓶|烧杯|试管|溶解|有机物|同系物|气密性|结构与|原电|鲁科|泡利|洪特|光度|银镜|守恒|碳链|价态|相似相溶|单体|石墨|金刚石|同素|周期律|三维模型|[Cc]ovalent|[Ii]onic|[Ee]lectrolysis|[Rr]edox|[Ss]toichiometr|[Hh]ydrogen|[Ee]nthalpy|[Mm]olecul|[Hh]ydrolysis|[Pp]eriodic table|[Aa]cid|[Oo]rganic|[Aa]lkane|[Hh]ybridization|[Ee]lectronegativity|[Cc]atalyst|酸雨|核磁|锈蚀|正四面体|蒸发|实验室|高考理综|丁达尔|配合物|价键|过渡态|电子云|水解|水的结构|合成|氨基|吸热|放热|阴极|阳极|勒[·沙]|周期性重复|吉布斯|能量最低|[0-9]-冠-|射线衍射|系统命名法|燃烧|标准状|标准态|电荷数|球棍|石油分馏|金属|腐蚀|有效碰撞|范德华|不饱和度|嘧啶|嘌呤|阿司匹林|维生素|空间构型|轨道重叠|热值计算|结构简式|过量少量|分散系|还原剂|还原性|质量数|咖啡因|香豆素|石灰|小苏打|质谱|芳香族|甲基橙|螯合物|裂化|裂解|电镀|配体|链节|尿素|共价|光气|电池|膨松剂|汽车限行|车用燃料|安全气囊|米酒|药品|量筒|玻璃仪器|过滤|中和热|选必|选择性必修|[图表]\s*\d+\s*[-－–—]|蛋白质|核外|合金|能级|肥皂|化肥|稀释|电导率|构造原理|[Mm]ol[/·]|[Vv]alence bond|[Ee]lementary reaction|[Aa]mmonia|[Ss]alts?\b|[Ss]odium|[Pp]olar|[Ee]th(?:ane|ene|yne|anol)|[Mm]eth(?:ane|anol)|[Ss]olub|选修[一二三123]|布赫纳|布赫讷|无细胞发酵`

// Negative instructions have to include their object: “别上网” still
// permits the textbook, while “仅限附件” does not. Avoid matching the
// character 别 inside 区别, 鉴别, 识别 and 分别.
const decline = `(?:不允许|不可以|不应该|不准|不应|不得|不能|不可|不要|不需要|不必|无需|无须|禁止|禁用|停用|不用|跳过|请勿|不许|不想|不希望|切勿|(?:^|[^区鉴识分])别|不)`
const localSource = `(?:教材|课本|原书|课内库|化学库|资料库|知识库|课程库|私有库|素材库|(?:本地|本机|校本|个人|学校|私有)的?(?:化学)?(?:库|题库|数据库|插件|索引|资料|资源|课程资源|检索|文件|工具|服务|知识库|资料库)|高中化学|chemview|化学视界|high-school-chemistry|skill|mcp|B[1-5]-[PD][0-9]+)`
const consultLocal = `(?:调|用|读|翻|进|动|碰|查|搜|看|找|启动|开启|启用|接入|连接|使用|动用|采用|调用|查询|查找|查看|查阅|检索|搜索|打开|加载|读取|访问|浏览|结合|引用|参考|利用|基于|按|根据|调取|翻阅|触发)`
const onlySource = `(?:^|[^不非勿别])(?:(?:只|仅仅?)(?:需要|需|要|允许|准|可|能|希望|想)?(?:仅限于?|限于?|用|从|以|凭|在|搜|使用|阅读|读|看|查|查阅|搜索|查找|检索|依据|依照|基于|根据|参考|参照|按照|按|靠|依靠)|限于|限用)`
const supplied = `(?:我(?:给(?:出|你|您)?|提供|上传|传(?:给你)?|发(?:给你)?|写|附上)的?|老师给的|我?给(?:你|您)的|我的|提供的|给定的|上传的|附上的|所给|所附|下列|以下|上面|下面|当前|本次的?|这次的?|这份|这张|这些|这段|这个|该|[一二两三四五六七八九十0-9]+(?:份|张|个)){0,3}`
const attachment = `(?:个人资料|个人库|个人素材|个人笔记|私人资料|内容|材料|资料|数据|笔记|课堂笔记|讲义|教案|课件|文本|文件|附件|附图|文档|题干|题面|这张图|这幅图|这几张图|该图|我提供的图|图片|图中|原文|PPTX?|PDF|DOCX?|幻灯片|(?:你|您)的?(?:自己的?)?(?:知识|常识)|已有知识|常识)`
const publicWeb = `(?:网搜|网页|互联网|网络|外网|网上|线上|公开(?:资料|来源|数据|文献|信息|内容|论文|网站)|外部(?:来源|资料|数据|信息|内容|检索))`

var excludeExplicit = regexp.MustCompile(`(?i)(?:` + decline + `|忽略|排除|略过|跳过)` +
	`(?:(?:再|先|去|在|主动|自动|额外|帮我|直接|从)|` + consultLocal + `){0,4}` +
	`(?:任何|我的|自己的?|你自己的?|你的|这套|五册|本地的?|本机的?|私有的?|个人的?|学校的?|原版|鲁科版|高中的?|化学){0,3}` + localSource +
	`|` + localSource + `(?:这次|本次|暂时|先|就|里|中|请|暂|都|再|本节课){0,3}` + decline + `(?:再|去|请)?(?:` + consultLocal + `)?(?:了)?(?:$|[,。;!、:？?])` +
	`|` + decline + `(?:再|额外|自动|去)?(?:用库|调库|调用库|搜索|检索|(?:` + consultLocal + `|从)(?:本机|本地)(?:找|查|搜|读取|查找)?(?:资料|材料|内容)?|(?:读|读取|查|看|搜|搜索|检索|查阅|翻阅)(?:本地的?|本机的?|任何|相关|额外){0,2}(?:书|库|资料|文件))(?:$|[,。;!、:？?])` +
	`|` + onlySource + supplied + attachment +
	`|` + onlySource + publicWeb +
	`|(?:按|根据|参考|基于|结合|用)` + supplied + attachment + `.{0,100}(?:其他|其余|别的|其它)(?:资料|材料|来源|数据库|信息源)(?:都|一律|全部)?(?:不用|别用|不要用|不需要|不参考|不采用|不要参考)` +
	`|(?:^|[^不非勿别])(?:只|仅仅?)(?:需|要|允许)?(?:联网|上网)` +
	`|(?:don['’]?t|donot|never|without|skip)(?:use|using|invoke|trigger|consult|consulting|read|reading|search|searching|check|calling|call|access|accessing|lookup|reference|referencing){0,2}(?:my|the|your|local|private|chemistry|any){0,3}(?:textbook|library|knowledgebase|chemview|chemistryvision|high-school-chemistry|mcp|skill)` +
	`|(?:no(?:local|private|chemistry|the|my){0,2}(?:textbooks?|library|chemview|mcp|skills?)|(?:useonly|onlyuse|basedonlyon|solely(?:basedon)?|onlyfrom)(?:my|the|these|your|attached|provided|uploaded){0,3}(?:files?|attachments?|documents?|handout|slides?|notes|text|data|web|online|internet|pdf|ppt)|(?:web|online|internet|attachment|attachments)only)` +
	`|uninstall|卸载.{0,10}(化学视界|chemview)|关闭.{0,12}(自动|识别|skill|chemview|化学视界)`)
var notExclusive = regexp.MustCompile(`(?:不应该|不能|不应|不允许|不可以|不要|不必|不用|别|请勿|无须|避免|禁止|切勿|不)(?:仅仅|只|仅|局限于|限于|限用)`)
var scopeQuotes = strings.NewReplacer("「", "", "」", "", "『", "", "』", "", "“", "", "”", "", "《", "", "》", "", "\"", "", "`", "", "*", "")

var onlyEdit = regexp.MustCompile(`(?i)(?:只|仅|单纯|纯粹)(?:需要|需|要|想|帮我|做|进行|负责|调整|改|修改|优化|处理|美化){0,3}(?:翻译|润色|校对文字|纠正错别字|错别字|排版|版式|字号|字体|格式|标点|语法)|(?:only|just)(?:translate|proofread|polish|reformat)`)
var editTask = regexp.MustCompile(`(?i)另存为?|(?:改|改下|改个|改一下|改成|修改|更改|换个|换|调整|重命名)(?:一下|这份|这个|该|的|新){0,2}文件名|重命名(?:文档|文件|课件)|导出(?:成|为)?(?:PDF|图片|JPG|PNG)|(?:转成|转为|转换为)(?:PDF|图片|JPG|PNG)|(?:内容|正文)(?:不动|不要动|不改|保持不变)|翻译|译成|译为|润色|错别字|换(?:个|一个|一下)?(?:字号|字体)|调整排版|改版式|改格式|^(?:please)?(?:translate|proofread|polish|reformat)`)
var alsoCheck = regexp.MustCompile(`(?:同时|并且|并|还要|还请|一并|顺便|再)(?:帮我|请|用教材|用课本)?(?:查|检索|参考|讲解|解释|分析|配平|核对|校核|核实|检查|查证|校正|回答|解答)`)
var manual = regexp.MustCompile(`(?i)(/skill:(?:chemistry-vision:)?high-school-chemistry|\bB[1-5]-[PD][0-9]+\b|(用|查|调|看|参考|打开|根据).{0,5}(化学视界|chemview))`)
var explicitCourse = regexp.MustCompile(`(?i)(高中|高[一二三123]|高考|高中学考|学业水平考试|鲁科版|选择性必修|选必[1-3一二三]|高中生|中学|化学课|化学教研|化学教材|化学教案|high.school|grade[ ]?(10|11|12))`)

// A generic mention of a “chemistry lesson” is not enough to move
// a middle-school, university or specialist request into the curriculum.
var highSchool = regexp.MustCompile(`(?i)(高中|高[一二三123]|高考|学业水平考试|选择性必修|选必[1-3一二三]|high.school|grade[ ]?(10|11|12))`)
var advanced = regexp.MustCompile(`(?i)(大学|高校|本科|研究生|专业课|考研|硕士|博士|有机化学竞赛|化学奥赛|论文|综述|文献|博士后|密度泛函|分子动力学模拟|分子对接|第一性原理|多体微扰|哈特里|薛定谔方程|配体场理论|量子化学|量子力学|蒙特卡洛|热力学第[一二三]|群论|配分函数|原位表征|轨道角动量|反应动力学拟合|量化计算|过渡态搜索|催化循环|晶体场分裂|催化剂设计|合成路线优化|活性位点|质谱仪维修|DFT|TD-DFT|ab initio|Gaussian|B3LYP|HOMO|LUMO|DLPNO|orca输入|RDKit|pymol|SN[12]|E2机理|HPLC|LC-MS|催化偶联|suzuki|vasp|university|graduate.level)`)
var notStudy = regexp.MustCompile(`(?i)(初中|初三|九年级|小学|中考|政治课|语文课|物理课|数学课|生物课|地理课|物理(?:学)?角度|物理题|数学题|高中数学|语文题|生物题|高中生物|高中物理|高中地理|价格|多少钱|市场行情|报价|股市|股票|投资|财报|基金|政策|采购|供应商|专利|产业链|工业设备|污水处理方案|收购|运输|推广文案|新闻稿|作文|散文|写首诗|写一首|做饭|食谱|皮肤|护肤|美容|日常|清洁|清洗|除垢|厨房|卫生间|减肥|服用|病人|患者|中毒怎么办|中毒急救|致癌|孕妇|婴儿|宝宝|吃了|误食|医院|治疗|剂量|药品说明|空气净化|甲醛检测|去甲醛|日程|排课|课表|教学反思格式|请假|报名|简历|简笔画|logo|壁纸|头像|旅行|修图|纯排版|会议通知|充电速度|汽车续航|电池续航|水质检测|环境监测报告|排放权|碳排放量|化学反应般|恋爱|感情|角色|情侣|明星|演员|两人之间|团队|代码报错|工程实现|前端|性能优化|动画脚本代码|API接口|编程|反向代理|数据结构|数据库|内存泄漏|服务器|Kubernetes|Linux|SQL|Docker|node\.js|Python脚本|生物学|光合作用|代谢途径|基因表达|细胞呼吸|遗传|摩尔定律|摩尔庄园|(?:足球|篮球|球赛|球队|昨晚|比赛|预测).{0,10}比分|比分(?:预测|直播)|磁共振检查|光电效应|传热学|试管婴儿|投篮|均衡策略|催化剂项目|不涉及化学|碳核算|企业排放|试剂报价|补水液|说明书用法|保质期|健康指导|能带上|带上高铁|携带规定|原子化CSS|原子操作|线程安全|单体架构|网页标题|[Hh][1-6]标题|标题格式|名字叫|起名字|生日祝福|家长会|班级通知|求职|工资|老师招聘|紧急处理|急救|电池.{0,8}(?:保养|健康|鼓包|老化|寿命|快充|换新|更换|耗电|掉电)|充不进电|掉电|汽车电瓶|设备维修|空气炸锅|怎么除锈|去除铁锈|铁锈怎么除|铁锈怎么去|地板|家用清理|怎么吃|如何吃|怎么补充|(?:每天|一天|每日)吃|摄入|营养|蛋白质含量|能吃吗|药物过敏|头痛|头疼|失眠|血型|副作用|做面包|发面|烘焙|语文修辞|电影|电视剧|人际关系|(?:老师|学生|朋友|同学|人|选手|同事|球员)之间.{0,5}化学反应|分子(?:、|,|与|和|及|或|/)?分母|分母(?:、|,|与|和|及|或|/)?分子|数组元素|网页元素|页面元素|有机蔬菜|有机食品|C\+\+|编译错误|语法错误)`)

// These words may name real molecules or classroom materials, but the
// requested action often concerns health, housekeeping, or device support.
var everydayUse = regexp.MustCompile(`行政会议|年终考核|门禁卡|开门|忘带钥匙|钥匙(?:忘带|丢了|丢失)|放假通知|通知.{0,10}放假|通知.{0,10}调休|(?:送|买).{0,8}礼物|洗面奶|汽车产品|电池.{0,6}循环次数|睡眠|一起吃|吃几片|饭后|感冒药|医生|用药|补充多少|能放多久|洗杯子|去油污|早餐|去铁锈|除水垢|家里.{0,8}甲醛|充不满|电池.{0,6}(?:延寿|耐用|托运|购买|哪里买|选品牌|哪个牌子|怎么选购|如何选购)|维修|鉴定费用|生日送|送礼`)

// Some B1 compounds occur in questions about self-care or shopping. A
// teacher's job title is not itself a request for course material.
var personalUse = regexp.MustCompile(`泡脚|坐浴|外用|泡手|洗脚|脚气|药店|处方药|过期|用药禁忌|想买|哪里(?:有卖|能买)|在哪儿买|去哪买`)

// B5 p.85 and B4 p.123 have terminology shared with biology and software.
// Do not use these words as unconditional reasons to open chemistry books.
var crossoverLesson = regexp.MustCompile(`遗传信息|碱基互补配对|结构数据库|\b(?:CSD|ICSD|PDB)\b`)
var chemicalRole = regexp.MustCompile(`(?:反应|氧化剂|还原剂|催化剂|电极|高锰酸钾|KMnO4).{0,14}角色`)
var youngAudience = regexp.MustCompile(`给(?:学龄前|幼儿园|小学生|儿童|小朋友)|儿童科普|幼儿园课`)

var nonChemistry = regexp.MustCompile(`(?i)(?:\b(?:DOM|CSS|JS|JavaScript)\b|面试|原子性|元素的?宽度|网页.{0,6}图标|视频.{0,4}H[1-6]|学术会议|开场白|(?:主角|我们俩|你们俩|他俩|她俩|运动员).{0,12}化学反应)`)
var skipExternalDB = regexp.MustCompile(decline + `(?:查询|访问|使用|查|调用|用|接入)?(?:任何)?(?:外部|公共|公开|外网|互联网)数据库`)
var htmlFormat = regexp.MustCompile(`(?i)\bHTML5?\b`)
var courseware = regexp.MustCompile(`(?i)(?:幻灯片|课件|(?:课上|教学|课堂|三维|3D|交互式?|互动式?|实验|分子)演示|互动课堂|交互课堂|PPTX?|PBT|演示文稿|教学页面|讲义|lesson|slides?|presentation)`)
var otherLevel = regexp.MustCompile(`初中|初三|九年级|小学|中考|高中(?:生物|数学|物理|地理|语文|英语)|(?:语文|数学|物理|生物|地理)课`)
var subject = regexp.MustCompile(`(?i)(化学|化學|chemistry|chemical |covalent |ionic |molecul(ar|e) |electrolysis|stoichiometr|redox |hydrogen bond|acid.base|electronegativity|valence bond|catalyst|alkanes?|enthalpy|hydrolysis|vsepr|periodic table|hybridization|elementary reaction)`)
var question = regexp.MustCompile(`(?i)(为什么|为何|怎么|如何|什么|比较|区别|原理|原因|定义|概念|解释|分析|区别|判断|相同|题|推算|写出|配平|相互转化|用量|消耗|多少|求|讲|能否|能不能|是不是|是否|作用|要点|变化|现象|第.{1,4}页|课本|教材|备课|上课|讲课|教案|课堂|课件|PPT|PBT|pptx|复习|板书|知识点|教案|图谱|演示|教学|查图|例题|对比|探究|实验|试题|题目|习题|试卷|三维|模型|构型|结构|形状|化学式|相对质量|show|why|explain|how|difference|describe|compare|teach|lesson|presentation)`)
var secondary = regexp.MustCompile(`(?i)(核素|蛋白质|糖类|淀粉|葡萄糖|油脂|酸雨|氨基酸|核外|二氧化碳|青蒿素|补铁剂|氧化|合金|物质的量|碳酸饮料|溶解|活泼金属|还原性|分子|原子|晶体结构|构型|可燃性|盐酸|正极|负极|阴极|阳极|元素|能级|吸附|金属|等电子|碱性|酸性|酸碱|自由电子|二价|焰色|石墨|金刚石|烯烃|卤族|正四面体|液晶|高分子|阴离子|阳离子|水解|沸点|熔点|甲醛|单质|有机|电子层|铝|铜|硫|钠|气体|溶液|氨水|铁锈|铁和|铁与|钢铁|食盐|氯|硅材料|结晶|电池|有机物|气密性|蒸馏|电导率|非金属|电化学|过滤实验|钢铁生锈|生锈|合成氨|实验室制|能量变化|核磁共振|肥皂|化肥|柠檬酸|醇|酚|苯|氨|核酸|气体摩尔体积|稀释|饱和溶液|周期律|酸和碱|酸与碱|反应方程|电解|结构式|溶解度|能量最低|酸式盐|单体|电子转移|质子数|质量数)`)

// Restrict charged species to familiar ions. A generic “letter + sign”
// also matches grades (A+), C++ and ordinary hyphenated identifiers.
var chargeForm = regexp.MustCompile(`\b(?:H|Na|K|Ag|Ca|Mg|Cu|Zn|Fe|Pb|Al|Ba|Li|Mn|Cr|Co|Ni|Sr|Hg|NH4|H3O|F|Cl|Br|I|S|O|N|OH|NO[23]|SO[34]|CO3|HCO3|HSO[34]|PO4|ClO[234]?|MnO4|SCN|CH3COO|CN|Cr2O7|CrO4)[1-4]?[+-](?:$|[^A-Za-z0-9+/-])`)
var science = regexp.MustCompile(`(?i)(化学式|分子|构型|离子|配平|原子|共价|催化剂|电极|化合价|有机合成|酸碱|滴定|mol/L|mol·L|mol[^a-z]|\\xrightarrow|VSEPR|正四面体|杂化|成键|氧化|化学键|平衡常数|求pH)`)
var classroom = regexp.MustCompile(`(?:备课|课本|教材|教案|授课|上课|课堂|课件|板书|教学|讲义|例题|复习|考点|试题|习题|试卷|这节课|这一课|这堂课)`)

// Several textbook projects are also routine household or social topics.
// Require school context for them, unlike distinctive technical terms.
var lessonProject = regexp.MustCompile(`(?:膨松剂|含氯消毒剂|氮的?循环|重污染天气.{0,6}汽车限行|车用燃料|安全气囊|自制米酒|甲醛的危害与去除|医用胶|实验安全|药品的?取用|过滤|质量守恒|认识晶体|玻璃仪器|量筒|烃)`)
var otherTextbook = regexp.MustCompile(`物理|数学|语文|英语|地理|政治|生物|历史`)
var textbookLocator = regexp.MustCompile(`(?:选修[123一二三].{0,5}[1-9][-–—][1-9][-–—][0-9]{1,2}|(?:鲁科版|选必[123一二三]|选择性必修[123一二三]|必修第?[一二12]册).{0,14}(?:第?[0-9]{1,3}页|[图表][0-9]-[0-9]-[0-9]+))`)
var figureLocator = regexp.MustCompile(`^(?:帮我|请|请帮我)?(?:查|查看|查找|找|打开|定位)?(?:一下)?[图表][1-9][-–—][1-9][-–—][0-9]{1,2}[。!?]?$`)
var distinctiveTopic = regexp.MustCompile(`(?:物质结构与性质|结构与极性|水的结构|有机化学基础|化学反应原理|选必[二2].{0,5}结构理论|(?:硅|氯|铁|硫|氮|铝|钠|镁|碳|磷)(?:及|与|和)其化合物|带电(?:的)?(?:橡胶棒|玻璃棒).{0,12}(?:水流|液流|细流)|(?:布赫纳|布赫讷|无细胞发酵).{0,30}(?:课本|教材)|走进化学科学|研究物质性质的方法和程序|元素与物质分类|铁的多样性|硫的转化|金属的?腐蚀|醛和酮|质量守恒定律|酯化|实验室安全|量筒.{0,8}加热|检验气密性|检查气密性|铁元素的检验|中和热|摩尔的?定义|镁条.{0,8}燃烧|(?:溴|氯|硝|卤)代反应|(?:常用|实验室)玻璃仪器|药品的取用|勒[·沙]夏?特列|配合物|球棍模型|燃烧热|化学试剂|化学仪器|分散系|配制溶液|还原剂|苯环)`)
var bareCore = regexp.MustCompile(`^(?:烃|摩尔|酯化|实验安全规范|氧化还原|共价|化合价|元素周期表)[。!?]*$`)
var plainGeneral = regexp.MustCompile(`(?i)^(高中|高[一二三]|选择性必修|鲁科版)?(化学|化學|chemistry)(备课|知识库|课|课件|课程|教案|资料|ppt|实验|复习|教材)?[?!。！]*$`)

var chemicalPair = regexp.MustCompile(`(Na|K|Ag|Cu|Zn|Mg|Cl|Al|Fe|Mn|钠|钾|银|铜|锌|铝|铁|锂|硅|氢|氯|碘)(与|跟|和|加入|放入|投入|在|溶于|遇到|[+＋]).{0,9}(水|酸|碱|氯|盐|氧|氢|气体|蒸气|反应|溶液|燃烧)`)

// Recognize a scoped continuation without treating an unrelated request
// about water, salt, or the letter O as a lesson.
var speciesFollowup = regexp.MustCompile(`^(?:那|如果|再|改为|改成|换成|换作|换为|如果换成){1,3}(?:氨|氧气|氮气|氢气|氯气|氢|溴|碘|氟|碳|硫|镁|钠|铝|钾|锌|铁|铜|硅)(?:分子|离子)?(?:怎样|会怎样|呢|如何)[!?。！？]*$`)
var englishTopic = regexp.MustCompile(`(?i)\b(ammonia|ethane|ethene|ethyne|ethanol|methane|methanol|sodium|salts?)\b.{0,40}\b(polar|solub[a-z]*|react[a-z]*|water|class|ionic|bonds?|atoms?|oxidation|equation|molecules?|combustion)\b|\b(compare|explain|balance|oxidation|reactions?|structure|polarity)\b.{0,32}\b(ammonia|ethane|ethene|ethyne|ethanol|methane|methanol|sodium|salts?)\b`)

var singleSpecies = regexp.MustCompile(`(丁达尔(现象|效应)|物质的?分类与转化|同素异形|同分异构|元素周期律|勒夏特列|鲁科版化学|电解质|化学计算|配平|分子极性|化学计量|分子间力|原子半径|离子半径|共价半径|构造原理|溶解平衡|化学实验|阿伏伽德罗|阿伏加德罗|化学反应|化学知识|正负电荷重心)`)

type scopeLex struct {
	Terms    []string
	Formulas []string
}
type trigger struct {
	Matched bool   `json:"matched"`
	Reason  string `json:"reason"`
}

func decide(input string, d scopeLex) trigger {
	return classify(input, func() (scopeLex, error) { return d, nil })
}

// A teacher may disallow personal records and still explicitly request the
// school texts. Mask ONLY the personal object for that combined request.
// All other opt-outs (including any second clause) keep their precedence.
const personalObject = `(?:我(?:的|自己(?:的)?|保存的)?|老师的|本机的?|本地的?)?(?:个人|私人)的?(?:资料库?|素材库?|知识库|库|档案|笔记|讲义|文件|收藏|版本)`

var personalPhrase = regexp.MustCompile(personalObject)
var outsideRequest = regexp.MustCompile(`(?:我和|我们|他们|两人|两个人|俩人|男女).{0,9}(?:之间|发生了|有了|产生了).{0,4}化学反应|(?:帮我买|下单|哪里买|购买|求购|代购).{0,12}(?:模型|器材|试剂|电池)`)
var groupedFormula = regexp.MustCompile(`(?:^|[^a-zA-Z])(?:[A-Z][a-z]?[0-9]*){1,3}\((?:OH|NO3|CO3|SO4|PO4|SO3|HCO3|NO2|ClO3|MnO4|NH4)\)[2-9]`)
var avoidPersonal = regexp.MustCompile(`(?:` + decline + `|忽略|排除|剔除|略过)(?:再|额外|自动|去|从|` + consultLocal + `){0,4}` + personalObject +
	`|` + personalObject + `(?:这次|本次|暂时|先|就|请|暂|都|再|本节课){0,3}` + decline + `(?:再|去|请)?` + consultLocal + `(?:了)?(?:$|[,。;!、:？?])`)

const bookObject = `(?:鲁科版|高中化学|五册|原版|原始|纸质|学校的?|本地的?){0,3}(?:教材|课本|原书|鲁科版)`

var requestBook = regexp.MustCompile(`(?:` + consultLocal + `|按|依|以|取自|照|从|限于?|仅限)(?:一下|一查|这套|我的|学校发的|高中|化学|给出的){0,3}` + bookObject)
var onlyBooks = regexp.MustCompile(onlySource + bookObject)
var avoidNetwork = regexp.MustCompile(decline + `(?:再|去|借助|` + consultLocal + `){0,3}(?:上网|联网|网络搜索|搜索引擎|外部数据库|网络资料|网络|网页|互联网|外网)`)

type sourceRules struct {
	block, excludePersonal, original, offline bool
}

func sourcePreferences(q string) sourceRules {
	q = notExclusive.ReplaceAllString(scopeQuotes.Replace(q), "共同")
	only := onlyBooks.MatchString(q)
	personal := avoidPersonal.MatchString(q)
	if personal && (only || requestBook.MatchString(q)) {
		// Preserve the character preceding 别. It may finish a separate opt-out.
		q = avoidPersonal.ReplaceAllStringFunc(q, func(hit string) string {
			return personalPhrase.ReplaceAllString(hit, "自存记录")
		})
	}
	return sourceRules{block: excludeExplicit.MatchString(q), excludePersonal: only || personal, original: only, offline: only || avoidNetwork.MatchString(q)}
}

// Delay even the lookup lexicon until the source restrictions have been
// evaluated. The hook sees only the current event, not previous turns.
func classify(input string, readLex func() (scopeLex, error)) trigger {
	text := strings.TrimSpace(notationChars(input))
	q := strings.Join(strings.Fields(text), "")
	// Respect an opt-out even at the end of a pasted handout. Only truncate
	// after checking the whole request, before scoring the local index.
	if text == "" || sourcePreferences(q).block || onlyEdit.MatchString(q) {
		return trigger{false, "未要求引用课程库"}
	}
	if editTask.MatchString(q) && !alsoCheck.MatchString(q) {
		return trigger{false, "仅翻译或编辑文字"}
	}
	d, err := readLex()
	if err != nil {
		return trigger{false, "无法读取课程词表"}
	}
	if utf8.RuneCountInString(text) > 4500 {
		text = excerpt(text, 4500)
		q = strings.Join(strings.Fields(text), "")
	}
	if manual.MatchString(text) {
		return trigger{true, "明确点名教材或工具"}
	}
	course := explicitCourse.MatchString(text)
	if outsideRequest.MatchString(q) && !classroom.MatchString(q) {
		return trigger{false, "非课程对话或采购"}
	}
	special := subject.MatchString(text) || science.MatchString(q)
	concept, chemword := false, false
	for _, s := range d.Terms {
		if strings.Contains(q, s) {
			concept = true
			break
		}
	}
	weak := secondary.MatchString(q)
	for _, s := range latinWord.FindAllString(text, -1) {
		if s == "RNA" || s == "DNA" || s == "PVC" || s == "NMR" || s == "H2" || s == "N2" || s == "O2" || s == "Ka" || s == "Kb" || s == "Kw" || s == "pH" || s == "CO" || s == "Co" || s == "NO" {
			weak = true
			continue
		}
		if s == "VSEPR" || s == "Ksp" || s == "sp2" || s == "sp3" {
			chemword = true
			break
		}
		for _, f := range d.Formulas {
			if f == s || len(f) > 3 && strings.EqualFold(f, s) {
				chemword = true
				break
			}
		}
	}
	if groupedFormula.MatchString(q) || chemicalPair.MatchString(q) || singleSpecies.MatchString(q) || chargeForm.MatchString(text) ||
		distinctiveTopic.MatchString(q) || bareCore.MatchString(q) || speciesFollowup.MatchString(q) || englishTopic.MatchString(text) {
		chemword = true
	}
	// Excluding external databases does not make a lesson a software question.
	contextQ := skipExternalDB.ReplaceAllString(q, "")
	// When a reaction participant has a "role", remove only this ambiguity.
	// Film, interpersonal, other-level and personal-use exclusions remain.
	if (chemword || concept) && chemicalRole.MatchString(q) {
		contextQ = strings.ReplaceAll(contextQ, "角色", "作用")
	}
	if youngAudience.MatchString(q) && !(highSchool.MatchString(q) && subject.MatchString(q)) {
		return trigger{false, "其他场景或学段"}
	}
	outside := notStudy.MatchString(contextQ) || contextQ == q && notStudy.MatchString(text)
	if personalUse.MatchString(q) && !(classroom.MatchString(q) || strings.Contains(q, "化学课") || science.MatchString(q)) {
		return trigger{false, "个人使用或选购"}
	}
	if htmlFormat.MatchString(text) && !courseware.MatchString(q) || outside || everydayUse.MatchString(q) || nonChemistry.MatchString(text) {
		// Keep real classroom applications and comparisons across subjects.
		// A generic school label or a chemistry noun alone is insufficient.
		high := highSchool.MatchString(text)
		lesson := high || strings.Contains(q, "化学课")
		chemistry := science.MatchString(q) || strings.Contains(q, "化学") && (chemword || concept || crossoverLesson.MatchString(q))
		offCourse := otherLevel.MatchString(q) && !(high && strings.Contains(q, "化学"))
		if !lesson || !chemistry || offCourse || !question.MatchString(text) || strings.Contains(q, "不涉及化学") || strings.Contains(q, "课表") {
			return trigger{false, "其他场景或学段"}
		}
	}
	if advanced.MatchString(text) && !(highSchool.MatchString(text) && (special || chemword || concept || weak)) {
		return trigger{false, "超出高中课程"}
	}
	if figureLocator.MatchString(q) || (textbookLocator.MatchString(q) || bookMarker.MatchString(q) && sectionMarker.MatchString(q)) && !otherTextbook.MatchString(q) {
		return trigger{true, "查教材图表或页码"}
	}
	if (course || classroom.MatchString(q)) && lessonProject.MatchString(q) {
		return trigger{true, "课程项目或实验操作"}
	}
	if concept || chemword {
		return trigger{true, "课程术语或化学式"}
	}
	if plainGeneral.MatchString(q) || course && (special || weak) {
		return trigger{true, "明确的化学课程"}
	}
	if question.MatchString(text) && (weak || special) {
		return trigger{true, "化学问题或教学材料"}
	}
	if special && (weak || strings.ContainsAny(text, "?？") || strings.Contains(q, "化学反应")) {
		return trigger{true, "物质与反应"}
	}
	if weak && utf8.RuneCountInString(q) < 9 && strings.ContainsAny(q, "?？") || strings.Contains(q, "pH=") || strings.Contains(q, "mol/L") {
		return trigger{true, "课程问答"}
	}
	return trigger{false, "缺乏高中化学相关依据"}
}
func scopeFile(root string) (scopeLex, error) {
	b, e := os.ReadFile(filepath.Join(root, "data", "scope.json"))
	var d scopeLex
	if e == nil {
		e = json.Unmarshal(b, &d)
	}
	return d, e
}
func promptText(x any) string {
	switch v := x.(type) {
	case string:
		return v
	case []any:
		var parts []string
		for _, p := range v {
			if t, ok := p.(map[string]any); ok && t["type"] == "text" {
				if text, ok := t["text"].(string); ok {
					parts = append(parts, text)
				}
			}
		}
		return strings.Join(parts, " ")
	}
	return ""
}

// A hook returns only library references. Do not echo or persist any prompt, session,
// directory, or file data. Unrelated or malformed events produce no output.
func runHook(root string, r io.Reader, w io.Writer) {
	defer func() { _ = recover() }()
	var event struct {
		Event  string `json:"hook_event_name"`
		Prompt any    `json:"prompt"`
	}
	if json.NewDecoder(io.LimitReader(r, 2<<20)).Decode(&event) != nil || event.Event != "UserPromptSubmit" {
		return
	}
	questionText := promptText(event.Prompt)
	if !classify(questionText, func() (scopeLex, error) { return scopeFile(root) }).Matched {
		return
	}
	l, e := load(root)
	if e != nil {
		return
	}
	var memo strings.Builder
	rules := sourcePreferences(strings.Join(strings.Fields(notationChars(questionText)), ""))
	memo.WriteString("化学视界已在本机查阅高中化学教材索引。适用于本次课程内容时，请参考 high-school-chemistry Skill 和 chemview MCP。遵守老师的资料范围。化学视界负责检索与取材，制作幻灯片请使用 Kimi 自带的演示文稿技能或 PPT 插件。")
	if rules.excludePersonal {
		memo.WriteString("检索时请为 search_chemistry、get_lesson、prepare_lesson 设置 excludePersonal=true，跳过个人资料和相关工具。")
	}
	if rules.original {
		memo.WriteString("本次只以核对过的教材原文和原图为依据。")
	} else if rules.offline {
		memo.WriteString("本次依照要求不联网取材。")
	} else {
		memo.WriteString("教材是私有参考源之一，允许时可同时检索公开资料并标明来源。")
	}
	hits := l.search(excerpt(questionText, 4500), 0, "", false, 3)
	for _, p := range hits {
		fmt.Fprintf(&memo, "\n候选 %s %s　%s", p.ID, p.Location, p.Title)
		if rules.original {
			continue
		}
		if p.Support != nil {
			if p.Support.Brief != "" {
				fmt.Fprintf(&memo, "　教学摘要（非引文）%s", p.Support.Brief)
			}
			if p.Support.Caution != "" {
				fmt.Fprintf(&memo, "　注意 %s", p.Support.Caution)
			}
		} else if len(p.Topics) > 0 {
			fmt.Fprintf(&memo, "　%s", excerpt(strings.Join(p.Topics, "、"), 46))
		}
	}
	if len(hits) > 0 {
		memo.WriteString("\n候选仅供定位，先核对相关性。用 read_chemistry_page 读原页，公式、条件、图表看 image=true。回答时可标注书名和印刷页码。")
	} else {
		memo.WriteString("\n用 get_lesson 查看课目，或按实际主题调用 prepare_lesson。")
	}
	_ = json.NewEncoder(w).Encode(map[string]any{"hookSpecificOutput": map[string]string{"hookEventName": "UserPromptSubmit", "additionalContext": memo.String()}})
}
