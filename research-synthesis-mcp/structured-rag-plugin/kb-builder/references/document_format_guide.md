# 知识文档格式指南

本文档补充 `shared/CONTEXT_FORMAT_SPEC.md`，聚焦于**文档作者**（即知识库搭建者）的实操指引。

---

## 文档命名

建议：`{region}-{topic}-{year}.md`

示例：
- `chaoyang-population-health-2025.md`
- `haidian-transport-governance-2024.md`
- `city-planning-white-paper-2025.md`

## Frontmatter 填写

### region（区域/领域）

**务必保持一致**。全文用同一个名称，不要混用「朝阳区」「朝阳」「CHAOYANG」。

同一个 region 下的所有文档使用完全相同的 region 字段值。这影响检索时的过滤逻辑。

### topic（主题）

一个文档一个 topic。如果一份数据同时涉及人口和交通，拆成两份文档。

### chain_id（唯一标识）

建议格式：`{region小写}-{topic小写}-{year}` 或 `{region小写}-{topic小写}-{日期}`

示例：`chaoyang-population-health-2025`

### connections（跨实体关联）

每个 connection 必须包含：
- `type`：causal / comparison / contradiction / reference
- `target`：目标 chain_id（确保目标文档存在或即将创建）
- `note`：一句描述，说清为什么存在这个关联
- `confidence`：你的信心程度

不要为了凑数而标注弱关联。标注那些对决策有实质影响的关联。

### tensions（对弈张力）

每个 tension 必须包含：
- `title`：简洁的标题
- `side_a` / `side_b`：明确的两方观点，不要只写「存在分歧」
- `conflict_dimension`：冲突的根源
- `verifiable_by`：如何验证谁对（写「无法验证」也行，但比空着好）
- `severity`：对决策的影响程度

---

## 正文三段式

### [数据层]

原则：
- 原始数据，不分析
- 包含时间、数字、单位、来源
- 标注关键实体（region、metric、value 等）

### [分析层]

原则：
- 从数据推导到见解
- 说明推导方法和假设前提
- 标注「推导依据」

### [结论层]

原则：
- 明确的判断、建议、行动方案
- 标注关联结论（指向其他 chain_id）
- 标注「可调用工具」

### 如果你的数据不符合三段式

如果你的数据只有数据没有分析，或只有结论没有数据——没问题。写你有的层即可。缺失的层检索时「逻辑链完整度」会标记为「部分」，LLM 会知道这里有缺口。

---

## 实体标注

格式：`[entity:{类型}:{值}]`

常用类型：
- region：区域名
- metric：指标名
- facility：设施名
- policy：政策名
- budget：预算
- indicator：指标
- source：数据源

**标注位置**：每个区块末尾的「关键实体:」行。

**标注数量**：1-5 个。太少没用，太多噪音。

---

## 工具建议

在结论层的「可调用工具」行标注。格式：`[skill:工具名]` 或 `[mcp:工具名]`

示例：
```
可调用工具: [skill:预算模拟] [mcp:市级卫生数据查询]
```

这些标注告诉 LLM「基于这个结论，可以进一步调用这些工具」。
