---
region: {区域名称}
topic: {主题名称}
chain_id: {唯一标识——建议用 region-topic-year 格式}
connections:
  - type: comparison|causal|contradiction|reference
    target: {关联到的 chain_id}
    note: {为什么关联}
    confidence: high|medium|low
tensions:
  - title: {张力标题}
    side_a: {A 方的数据/结论/假设}
    side_b: {B 方的数据/结论/假设}
    conflict_dimension: 方法论|前提假设|利益立场|数据源
    verifiable_by: {用什么方法验证}
    severity: high|medium|low
---

# {区域} · {主题}

> 最后更新: {日期}
> 数据来源: {来源}

### [数据层] {数据标题}

{原始数据内容。包含数字、时间、来源。}

来源: {数据的具体出处}
关键实体: [entity:类型1:值1], [entity:类型2:值2], ...

---

### [分析层] {分析标题}

{推导过程。从数据出发，说明用了什么方法、基于什么假设。}

推导依据: {从哪些数据推导来，用什么方法}
关键实体: [entity:类型:值], ...

---

### [结论层] {结论标题}

{判断、建议、行动方案。}

关联结论: → 可对比 [entity_id:{其他 chain_id}]
可调用工具: [skill:工具名称] [mcp:工具名称]
