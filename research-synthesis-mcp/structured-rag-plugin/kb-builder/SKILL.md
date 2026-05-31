---
name: kb-builder
description: 引导用户将结构化知识库转换为可索引的 markdown 文档——设计 frontmatter 元数据、标注实体与逻辑链、标记跨实体联系与对弈张力，批量索引入库。
---

# KB Builder — 知识库搭建

将你的结构化知识（区域数据、政策分析、行业研究等）转换为 Structured RAG 可索引的格式，标注逻辑链、隐藏联系和对弈张力。

## 触发条件

- 用户说「我要搭建知识库」「帮我整理这些数据」「把这些文档做成可检索的」
- 用户有大量结构化数据想喂给 RAG
- 用户已有数据但不知道用什么格式组织

## 前置条件

运行此 skill 前，确认：
- MCP Server `structured-rag` 已配置并运行
- 用户有可用的知识库数据（任何格式：现有文档、数据库导出、表格等）

---

## 工作流

### 阶段 0：理解数据结构

先从用户那里搞清楚三件事：

1. **数据的主组织维度是什么**（如按区域、按行业、按时间）——这决定了 region 字段
2. **数据内部包含哪些主题**（如人口、交通、经济、环境）——这决定了 topic 字段
3. **数据中是否存在逻辑链**（原始数据→分析→结论）——这决定了是否需要拆解

**在这个阶段不要讨论格式细节**。先搞清楚用户有什么、怎么组织的。

### 阶段 1：设计 frontmatter 模型

基于阶段 0 的理解，和用户一起设计 frontmatter 字段：

```yaml
region: 朝阳区          # 主组织维度
topic: 人口与公共服务    # 主题
chain_id: chaoyang-population-health-2025  # 唯一标识
connections:            # 跨实体关联
  - type: comparison
    target: haidian-health-config-2025
    note: 两区人口密度相近，卫生站策略相反
    confidence: high
tensions:               # 对弈张力
  - title: 人口增速假设 vs 实际
    side_a: 市级假设 1%
    side_b: 本区实际 2.1%
    conflict_dimension: 前提假设
    verifiable_by: 对比原始统计年鉴
    severity: high
```

和用户确认：
- region 和 topic 的取值集合是否合理
- chain_id 的命名规则
- 是否需要额外的自定义字段

### 阶段 2：试写第一份文档

选一个最典型的数据单元，按文档格式规范写第一份。结构：

```markdown
### [数据层] 标题
内容...
关键实体: [entity:类型:值], ...

### [分析层] 标题  
内容...
推导依据: ...
关键实体: ...

### [结论层] 标题
内容...
可调用工具: [skill:名称] ...
```

关键原则：
- **三段式不是强制的**。如果你的数据没有分析或结论，可以只有数据层。但「逻辑链完整度」会标记为「部分」。
- **每个区块至少一个关键实体**。实体标注是后续 chain 调用的基础。
- **不要为了写分析而编造分析**。知识库里有什么就写什么。

### 阶段 3：标注联系与张力

这是本 skill 和普通文档整理最大的区别——不是只整理单条内容，而是标注它们之间的关系。

**联系（connections）**：哪些逻辑链之间存在关联？参考 `shared/connections_taxonomy.md` 的四种类型（causal, comparison, contradiction, reference）。

**张力（tensions）**：哪些地方存在矛盾？包括：
- 同一个区域的不同数据源
- 不同区域的策略对比
- 上级政策和下级实际之间的差异

**标注原则**：
- 宁缺毋滥：不需要为了「看起来全面」而强行标注弱关联
- 重点标注「对决策有影响」的联系和张力
- 写清楚「可验证方式」——没有验证路径的张力标注价值有限

### 阶段 4：批量生成文档

当用户认可模板后，帮助批量生成。策略：
- 先列一个 inventory（所有待索引单元的表）
- 优先处理高优先级的（数据量大的、查询频率高的）
- 每个文档保存为一个独立 .md 文件

### 阶段 5：索引入库

用 `mcp__structured-rag__index_document` 逐个索引。索引时确认：
- frontmatter 解析正确
- 实体标注被识别
- connection 和 tension 入库

---

## 参考规范

- 文档格式：`kb-builder/references/document_format_guide.md`
- 联系分类：`shared/connections_taxonomy.md`
- 上下文格式：`shared/CONTEXT_FORMAT_SPEC.md`
- 模板文件：`kb-builder/templates/knowledge_document_template.md`

## 记忆更新

每轮搭建结束后，记录用户的：
- 知识库的领域和结构
- region/topic 的取值集合
- 特殊的数据特征（如跨区域关联多、内部矛盾多）
