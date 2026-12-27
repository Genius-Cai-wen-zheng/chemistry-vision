# 给 Agent 的只读查询说明

在 Kimi Code 或 Kimi Work 中先调用 `library_overview`。`database` 指向 `data/chemistry.sqlite`，`catalog`、`models` 是同版本的 JSON，`application` 给出只读资源根目录。教案和个人材料在返回的 `workspace` 中单列。不要把教师的个人文档写入这三个索引。

如果宿主只允许通过 MCP 访问信息，用 `search_chemistry`、`get_lesson`、`trace_chemistry`、`find_figures`、`find_visuals`、`read_visual` 和 `read_chemistry_page`。读图、引用检查、导出、个人版本修改走 MCP，这也会保留本次会话的原件查阅记录。数据库适合做多项比较、批量整理、题材规划和数值复算。

只查教材或明确排除个人资料时，给 `prepare_lesson`、`search_chemistry` 和带 ID 的 `get_lesson` 增加 `"excludePersonal":true`，跳过个人检索。不要打开个人资料目录或调用个人资料工具。

## 打开方式

```python
from pathlib import Path
import sqlite3

def open_catalog(database):
    conn = sqlite3.connect(Path(database).resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("pragma query_only=ON")
    return conn
```

用支持 FTS5 的 SQLite 3.34 及以上版本。用参数替代拼接用户输入。若需要视图和列名，查询 `sqlite_schema` 和 `PRAGMA table_info(...)`。数据按下列关系组织。

| 要查的内容 | 表或视图 | 注意事项 |
|---|---|---|
| 出处和核对提示 | `source_credits`、`pages`、`annotations` | `source` 是页标识，`paper` 是纸书页，`pdf` 是 PDF 序号。原图优先于文本层 |
| 全册结构 | `books`、`chapters`、`lessons`、`topics`、`lesson_steps` | 课目 ID 用文本，含项目编号。`evidence` 是核过页的短引，`point` 与 `note` 是教学辅助 |
| 知识联系 | `relations`、`paths`、`path_steps` | 先看边的说明。主题路径允许老师重排 |
| 插图和表格 | `figures`、`table_data`、`cells` | `code` 是取图编号。选区使用页宽和页高的千分比。数值的角标、单位、列标题与脚注须回看原图 |
| 演示和文件 | `topic_guide`、`visuals`、`visual_sources`、`lesson_visuals`、`visual_parts`、`related_models`、`states`、`media_files` | 预览和文件路径相对于 `application`。组合素材的 GLB 分列在各部件名下。`seq` 从 1 开始 |
| 模型 | `models`、`atoms`、`bonds`、`angles` | 坐标单位 Å，键长列 `pm` 的单位为 pm，夹角单位度。`vertex` 表示顶点。晶格和电子云要看 `geometry` 的具体定义 |
| 有机转化 | `reactions`、`reaction_species` | `conditions` 单列。`coefficient` 保留聚合物的 n 表达式。`symbol` 记录 ↑ 或 ↓。`model` 为空时用式子表达，不要臆造离散分子 |
| 检索 | `vocabulary`、`fulltext` | 三字符索引区分大小写。短词可用 `instr`，CO 与 Co 含义不同。检索结果需对照原页 |

## 可直接使用的查询

```sql
SELECT lesson, seq, source, title, coverage, visual, name
FROM topic_guide WHERE lesson='422'
ORDER BY seq, visual;

SELECT source, book, paper, pdf, caution
FROM source_credits WHERE source IN ('B4-P53','B4-P54','B5-P117');

SELECT visual, atom1, vertex, atom3, degrees
FROM angles WHERE visual IN ('lab/mol/H2O','lab/mol/NH3');

SELECT a.visual, a.name AS substrate, p.name AS product,
       r.equation, r.conditions, r.sources
FROM reaction_species AS a
JOIN reaction_species AS p ON p.visual=a.visual
JOIN reactions AS r ON r.visual=a.visual
WHERE a.side='reactant' AND p.side='product'
  AND a.name='溴乙烷' AND p.name IN ('乙醇','乙烯');

SELECT seq, source, question, name, observations, explanation, caption, preview, svg
FROM states WHERE visual='demos/organic/55' ORDER BY seq;

SELECT r.position, m.visual, m.name, m.formula, m.source, m.url
FROM related_models r JOIN models m ON m.visual=r.model
WHERE r.visual='explore/x4-pairs' ORDER BY r.position;

SELECT kind, ref, heading FROM fulltext
WHERE fulltext MATCH '"分子极性"' LIMIT 8;
```

引用某一步时优先取 `states.source` 和 `states.question`。步骤可能跨页，不能直接套用 `visuals.source`。`related_models` 按 `position` 列出本主题选用的模型。`context` 对应 `read_visual` 的 `visual.modelNote`，解释怎么观察、哪些推断不能仅凭模型做出。引用某一步的反应物仍需核对该步图文。

取材后按 `visual` 或 `source` 回到 MCP 看图、校核与导出。应用更新后重新取得索引路径，检查 `metadata` 中的版本与文件摘要。不要混用新旧版模型坐标、图号和预览。
