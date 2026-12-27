package main

import (
	"bytes"
	"encoding/json"
	"os"
	"regexp"
	"strings"
	"testing"
)

var curriculum = []string{
	"帮我备一节高中化学课", "后天高二讲盐类水解，先从泡沫灭火器讲起", "给鲁科版必修一化学教案提建议", "就高考化学知识点整理一页", "化学老师要做 PPT，帮我读一下教案", "高一下化学选择性必修二查书", "选必三有机化学基础，找个例题", "给我一张图，原子核外电子排布", "查一下图 2-2-17，鲁科版化学", "B4-P57#1", "化学视界里查找苯", "请在高中化学课上解释一下正四面体", "能否以大学的氢原子模型补充高中化学电子云？", "化学课堂，钢铁生锈是怎么回事", "化学课上的铁三角怎么讲", "高考理综 有机推断复习", "初高中化学衔接，怎么解释酸碱中和",
	"钢铁的电化学腐蚀", "铁与水蒸气的反应条件", "配平方程式 Fe + HCl = FeCl2 + H2", "氨气为什么极易溶于水", "比较水分子和氨分子的键角", "合成氨工艺有什么特点", "氢气燃烧化学方程式", "水的电离", "过氧化钠和二氧化碳", "燃料电池负极怎么写", "物质的量浓度配制教案", "写出制取氯气的反应方程式", "丁达尔效应", "活化能", "滴定曲线", "用侯氏制碱法讲平衡移动，配几幅教材图", "选必一原电池知识图谱", "氯化银溶解平衡", "NaCl 晶胞", "溶液的pH怎么算", "Ksp 和溶解度的关系", "NH₃、CH₄、H₂O键角", "CO2+H2O", "H₂O 和 CO₂", "Fe³⁺和 Fe²⁺怎样检验？", "HCl", "NaOH", "FeCl3 跟 KSCN", "SO₂", "H2SO4和金属的反应", "Na⁺ 是什么", "Cl- 的电子式", "如何画出甲烷的三维模型", "将氨的球棍模型放入 PPT", "乙烯和溴水", "配位键和共价键有何区别", "糖类和蛋白质怎么讲", "青蒿素分子的结构", "解释石墨和金刚石是同素异形体", "非极性分子", "轨道杂化的讲义", "sp3杂化轨道", "VSEPR", "盖斯定律", "化学平衡", "苯的加成条件是什么", "有机合成路线怎么设计", "有机物同分异构", "水解反应讲解", "银镜反应", "氨基酸的两性怎么讲", "乙酸乙酯的制备", "乙醇和苯酚怎么比较", "分液漏斗如何使用", "无水硫酸铜能否用于检验水", "解释氢键", "给我讲解溶度积常数", "原子的电负性周期变化", "证明配平守恒", "平衡常数只跟温度有关吗", "H2O 的沸点为什么比 H2S 高", "图谱中元素周期表在哪里", "α-氨基酸", "Na 与水反应", "气体摩尔体积",
	"Why is H2O polar?", "Explain VSEPR theory", "Compare covalent and ionic bonds", "high school chemistry lesson", "What is a mole in chemistry?", "查高考化学酸碱滴定的图", "取代与加成反应区别", "检验气密性的方法", "反应焓变", "给选必二的晶体结构做 PPT", "硫酸的工业制备", "高二晶胞计算", "配合物稳定性", "物质分类与转化", "摩尔质量", "怎么判断碳原子是否共面", "老师备课，解释氧化还原的概念", "Al 和稀盐酸", "找锌铜电池图片", "周期律中半径怎么比较", "鲁科版必修第二册化学资料有哪些",
}

// The host checks the regular expression before starting the executable.
// A match here only permits the local classifier to inspect a request.
func TestScopeVocabularyAndLessons(t *testing.T) {
	lex, err := scopeFile("../dist")
	if err != nil {
		t.Fatal(err)
	}
	first := regexp.MustCompile(hookPrefilter)
	for _, list := range [][]string{lex.Terms, lex.Formulas} {
		for _, word := range list {
			if !first.MatchString(word) {
				t.Errorf("host prefilter misses %q", word)
			}
		}
	}
	var catalog struct{ Lessons []struct{ Title string } }
	raw, err := os.ReadFile("../dist/data/library.json")
	if err != nil {
		t.Fatal(err)
	}
	if err := json.Unmarshal(raw, &catalog); err != nil || len(catalog.Lessons) != 65 {
		t.Fatal("lesson index", len(catalog.Lessons), err)
	}
	for _, lesson := range catalog.Lessons {
		q := "请按高二课程讲讲" + lesson.Title
		if !first.MatchString(q) || !decide(q, lex).Matched {
			t.Errorf("unrecognized curriculum topic %q", q)
		}
	}
	t.Logf("prefilter checked %d terms and %d formulas; %d lesson requests", len(lex.Terms), len(lex.Formulas), len(catalog.Lessons))
}

func TestScopeInstructionsAndAmbiguity(t *testing.T) {
	lex, err := scopeFile("../dist")
	if err != nil {
		t.Fatal(err)
	}
	first := regexp.MustCompile(hookPrefilter)
	include := []string{
		"范德华力", "勒·夏特列原理", "勒沙特列原理", "金属的腐蚀与防护", "石油分馏", "共价", "还原剂", "质量守恒定律",
		"Br₂", "Cl2", "写出Fe2+的检验方法", "Fe3+ 与 KSCN", "Cu²⁺ 如何检验", "H+如何检验", "SO₄²⁻", "Cr₂O₇²⁻",
		"请查图 2-2-17", "鲁科版图2-2-17", "帮我查鲁科版选必二第57页", "图2-2-17", "选必二第57页",
		"量筒能不能加热", "常用玻璃仪器怎么选", "高二做过滤操作", "气密性怎么检查", "氯气与钠之间的化学反应",
		"不要联网，请根据教材解释盐类水解", "不用外网，只查本地课本，氨和水的键角有何区别",
		"比较水和氨的区别，参考教材", "翻译并解释原电池的工作原理", "请润色教案，顺便核对化学方程式",
		"/skill:chemistry-vision:high-school-chemistry", "用化学视界比较初中和高中对氧化的解释",
	}
	exclude := []string{
		"不用课本，按我的笔记解释盐类水解", "不要查本地资料，解释盐类水解", "不要检索资料，讲讲原电池",
		"这次不查本地库，氨气制备怎么讲", "不用搜索，解释盐类水解", "别引用课本，讲讲原电池",
		"不要搜索本地库，解释酸碱中和", "不要使用化学视界，解释盐类水解", "只根据我提供的笔记，讲解氨气",
		"B4-P57#1 只是编号，请不要查教材", "Do not use the textbook. Explain covalent bonds.",
		"帮我翻译一段关于氨气的英文", "只翻译 B4-P57 的文字", "只润色，不要回答内容：高一化学课件",
		"这是一张化学课表，请只帮我改版式", "把高中化学课件中的文字翻译成英语", "手机电池如何保养", "电池充不进电怎么办",
		"食品中的蛋白质含量怎么算", "地板上铁锈怎么除", "气体中毒应该怎么急救", "看完电影有什么反应？",
		"怎么平衡工作和家庭？", "如何分析老师和学生之间的化学反应", "自制米酒", "怎样判断安全气囊是否失灵",
		"初中化学课怎么讲氧化还原反应", "大学化学课上讲 SN2 反应机理", "请查鲁科版物理第57页",
		"为什么 A+ 比 B- 高", "C++为什么编译失败", "N+1 查询怎么优化", "H-1B 如何申请", "请解释分子分母的关系",
	}
	for _, q := range include {
		if !first.MatchString(q) || !decide(q, lex).Matched {
			t.Errorf("expected lookup for %q", q)
		}
	}
	for _, q := range exclude {
		if r := decide(q, lex); r.Matched {
			t.Errorf("unexpected lookup for %q (%s)", q, r.Reason)
		}
	}
	t.Logf("in-course %d; excluded %d", len(include), len(exclude))
}

func TestScopeLongPromptOptOut(t *testing.T) {
	msg := "请解释盐类水解。" + strings.Repeat("课堂笔记", 1200) + "只用我的笔记，请不要查课本。"
	input, err := json.Marshal(map[string]any{
		"hook_event_name": "UserPromptSubmit",
		"prompt":          []any{map[string]string{"type": "text", "text": msg}},
	})
	if err != nil {
		t.Fatal(err)
	}
	var out bytes.Buffer
	runHook("../dist", bytes.NewReader(input), &out)
	if out.Len() != 0 {
		t.Fatal("opt-out after the search excerpt was ignored")
	}
}

var unrelated = []string{
	"明天会下雨吗", "明天给老师排课", "我想做一份 PPT", "试试这个工具", "帮我写安装说明", "介绍一下物理课的电子学", "帮我安排高中化学课表", "给化学老师写生日祝福", "老师今天教什么", "高二数学等比数列", "高中生物 ATP 水解与蛋白质合成", "高考语文阅读", "大学无机化学，求晶体场分裂参数", "研究生论文，用 DFT 算 NH3 吸附能", "DFT 计算 CO2 的振动频率", "从配分函数推导气体热容", "单细胞多组学研究", "分子动力学模拟的力场参数", "初中化学制取氧气教案", "小学科学过滤脏水", "中考酸碱盐练习", "比较初中物理与数学题型", "有机化学考研 SN2 反应", "有机合成路线优化论文", "粒子物理实验室数据", "计算 Kb 和 MB 之间的换算", "统计 CO2 排放量用于企业碳核算", "帮我写 AI 代码性能优化方案", "将这篇乙醇说明书翻译成法语", "不要查教材，只润色这句化学段落", "无需调用知识库，讨论化学平衡", "不用高中化学，写一段文案", "关闭化学自动识别", "卸载化学视界",
	"感情中的化学反应", "这两个演员怎么才有化学反应", "恋爱里的化学反应是比喻吗", "两人之间有化学反应是什么意思", "摩尔定律是什么", "手机电池续航下降", "燃料电池股票有投资价值吗", "工业乙醇价格走势", "甲醛检测多少钱", "乙醇湿巾怎么清洁手机", "今天适合用含氯消毒剂拖地吗", "婴儿误食小苏打怎么办", "葡萄糖补水液用量", "蛋白质一天吃多少", "氢气球可不可以带上高铁", "铁锅生锈如何清洗", "对联要押什么韵", "锂电池价格", "任务队列满足动态平衡吗", "git 分支冲突如何解决", "数据库如何过滤重复记录", "摩尔庄园怎么玩", "用Python脚本解析化学式", "原子化 CSS", "原子操作如何保证线程安全", "电子邮件怎么写", "为什么关闭电子邮箱", "设计 H2 标题", "如何用 H2 做内存数据库", "PHP 和 Python 对比", "清洗餐盘的小苏打用量", "地理课上如何讲氮循环", "珍珠项链保养", "薯片的淀粉含量是多少", "运动减肥和脂肪燃烧", "门店省电措施", "她的名字叫氯气", "试管婴儿移植以后", "项目投资收益", "Java中什么是单体架构", "稳定性和对称性怎么证明", "1/2加上3/4等于多少", "给我讲一下牛顿运动定律", "有没有免费的题库", "自然语言模型", "CO 是公司缩写吗", "大学专业化学选择就业方向", "化学老师班级家长会通知",
}

func TestChemistryScope(t *testing.T) {
	s, e := scopeFile("../dist")
	if e != nil {
		t.Fatal(e)
	}
	first := regexp.MustCompile(hookPrefilter)
	for _, x := range curriculum {
		if !first.MatchString(x) {
			t.Error("pre-filter", x)
		} else if r := decide(x, s); !r.Matched {
			t.Error("false negative", x, r.Reason)
		}
	}
	for _, x := range unrelated {
		if r := decide(x, s); r.Matched && first.MatchString(x) {
			t.Error("false positive", x, r.Reason)
		}
	}
	t.Logf("in-course %d; out-of-scope %d", len(curriculum), len(unrelated))
}
func TestRecall(t *testing.T) {
	for _, c := range []struct {
		q    string
		good bool
	}{
		{`{"hook_event_name":"UserPromptSubmit","prompt":"请比较H₂O和CO₂分子的极性 SECRET-SHOULD-NOT-APPEAR"}`, true},
		{`{"hook_event_name":"UserPromptSubmit","prompt":[{"type":"text","text":"化学平衡移动"}]}`, true},
		{`{"hook_event_name":"UserPromptSubmit","prompt":"如何实现数据库事务"}`, false},
		{`{"hook_event_name":"UserPromptSubmit","prompt":"摩尔定律"}`, false},
		{`{"hook_event_name":"PreToolUse","prompt":"化学方程式"}`, false},
		{`invalid`, false},
	} {
		var buf bytes.Buffer
		runHook("../dist", strings.NewReader(c.q), &buf)
		if c.good {
			var d struct {
				HookSpecificOutput struct{ AdditionalContext string }
			}
			if json.Unmarshal(buf.Bytes(), &d) != nil || !strings.Contains(d.HookSpecificOutput.AdditionalContext, "候选 B") || strings.Contains(buf.String(), "SECRET") {
				t.Fatal(c.q, buf.String())
			}
		} else if buf.Len() > 0 {
			t.Fatalf("emitted unexpected data %v", buf.String())
		}
	}
}

func TestScopeTeacherTasks(t *testing.T) {
	for _, name := range []string{"scope", "crossover"} {
		t.Run(name, func(t *testing.T) { checkRequests(t, name) })
	}
}

func checkRequests(t *testing.T, name string) {
	t.Helper()
	var rows []struct {
		Question string `json:"question"`
		Expected bool   `json:"expected"`
	}
	b, err := os.ReadFile("testdata/" + name + ".json")
	if err != nil {
		t.Fatal(err)
	}
	if err := json.Unmarshal(b, &rows); err != nil || len(rows) < map[string]int{"scope": 340, "crossover": 45}[name] {
		t.Fatal("scope fixture", err)
	}
	lex, err := scopeFile("../dist")
	if err != nil {
		t.Fatal(err)
	}
	hook := regexp.MustCompile(hookPrefilter)
	for _, r := range rows {
		decision := decide(r.Question, lex)
		if decision.Matched != r.Expected || r.Expected && !hook.MatchString(r.Question) {
			t.Errorf("expected %v, hook %v, %s: %s", r.Expected, hook.MatchString(r.Question), decision.Reason, r.Question)
		}
	}
	t.Logf("curriculum and instruction cases %d", len(rows))
}

func TestScopeRespectsSourceBeforeLexicon(t *testing.T) {
	for _, tc := range []struct {
		prompt string
		allow  bool
	}{
		{"只看这张图，分析水的电解。", false},
		{"仅限附件，回答高中化学分子极性问题。", false},
		{"只看网上资料，讲解分子极性。", false},
		{"只阅读附件，回答高中化学中的遗传信息如何传递。", false},
		{"高中化学课讲结构数据库，仅限本次附件。", false},
		{"只阅读这次的课件，解释碱基互补配对。", false},
		{"不要只阅读这次的讲义，也用高中化学课本查遗传信息。", true},
		{"讲解分子极性。请勿调用化学视界。", false},
		{"不要查“化学视界”，解释分子极性。", false},
		{"高中化学分子极性，no local textbooks", false},
		{"解释分子极性。" + strings.Repeat("老师记录", 2000) + "不查教材", false},
		{"不用外部数据库，查教材，解释分子极性。", true},
		{"不要只看附件，也请查教材讲分子极性。", true},
		{"只查教材，讲分子极性。", true},
		{"用教材讲解分子极性。", true},
	} {
		reads := 0
		decision := classify(tc.prompt, func() (scopeLex, error) {
			reads++
			return scopeLex{}, nil
		})
		expected := 0
		if tc.allow {
			expected = 1
		}
		if decision.Matched != tc.allow || reads != expected {
			t.Errorf("%.48s: %v, lexicon opened %d times (expected %d)", tc.prompt, decision, reads, expected)
		}
	}
}

func TestScopeSourceInstructions(t *testing.T) {
	cases := []struct {
		question                        string
		block, personal, books, offline bool
	}{
		{"不读取个人资料，只查原书里分子的空间结构。", false, true, true, true},
		{"不读个人资料，请用鲁科版解释分子极性。", false, true, false, false},
		{"请用教材讲铜锌原电池，不要联网。", false, false, false, true},
		{"不联网，不读个人库，请查教材讲解分子极性。", false, true, false, true},
		{"个人资料不要用，查教材解释分子极性。", false, true, false, false},
		{"请不要查教材别看个人资料，解释分子极性。", true, true, false, false},
		{"不要只查教材，也看网络资料，解释分子极性。", false, false, false, false},
		{"只用教材，讲分子极性。", false, true, true, true},
		{"高中化学仅查原书，不用个人资料，简述高锰酸钾在反应中的角色。", false, true, true, true},
		{"请查教材比较水和氨的键角。", false, false, false, false},
	}
	for _, v := range cases {
		t.Run(v.question, func(t *testing.T) {
			var out bytes.Buffer
			in, _ := json.Marshal(map[string]any{"hook_event_name": "UserPromptSubmit", "prompt": v.question})
			runHook("../dist", bytes.NewReader(in), &out)
			s := out.String()
			if v.block {
				if s != "" {
					t.Error("unexpected content", s)
				}
				return
			}
			if s == "" || strings.Contains(s, "excludePersonal=true") != v.personal ||
				strings.Contains(s, "可同时检索公开资料") == v.offline || strings.Contains(s, "只以核对过的教材") != v.books ||
				v.books && strings.Contains(s, "教学摘要") {
				t.Error("incorrect reference scope", s)
			}
		})
	}
}
