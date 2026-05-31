# 交付协议（Handoff Schemas）

**版本**: 0.1.0
**状态**: draft
**本文件为** research-synthesis-plugin 中四个 skill 之间的数据交付格式定义。

---

## 1. structured-rag → evidence-mapping

### 输入

来自 `structured-query` 的结构化上下文（格式见 `structured-rag-plugin/shared/CONTEXT_FORMAT_SPEC.md`）。

```
query_knowledge_base 返回的上下文 markdown
├── 元信息 (region, topic, chain_id, score)
├── 逻辑链 (数据层 → 分析层 → 结论层)
├── 隐藏联系 (causal, comparison, contradiction, reference)
├── 对弈张力 (tension: 立场A vs B, 冲突维度, 可验证方式)
└── 可调用工具 (skill/mcp 建议)
```

---

## 2. evidence-mapping → hypothesis-lab

### 输出：模式报告（Pattern Report）

```markdown
## 证据模式报告 — {研究主题}

### 模式 1: {模式名称}
- 类型: 矛盾/趋同/空白/级联
- 涉及实体: [entity_id:A], [entity_id:B], ...
- 发现: {2-3 句描述发现}
- 证据基础:
  - {证据 1} (来源, 强度)
- 候选假设: {一句候选假设陈述}
```

---

## 3a. hypothesis-lab（多假设比较）→ 研究者 / verification-protocol

### 输出：多假设比较报告（Multi-Hypothesis Comparison Report）

当辩论了 2+ 个假设时，在辩论综合报告之后额外产出：

```markdown
## 多假设比较报告

### 假设间关系矩阵
| | H1: {标题} | H2: {标题} |
|---|---|---|
| H1 | — | {互斥/互补/层级/独立} |
| H2 | — | — |

### 证据重叠分析
- 共享证据: ...
- 独立证据: ...
- 风险: 如果共享证据被推翻，{N} 个假设同时受影响

### 优先验证建议
- 第一优先: {H?} — 原因: ...
- 不推荐优先: {H?} — 原因: ...
```

---

## 3. hypothesis-lab → verification-protocol

### 输出：辩论综合报告（Debate Synthesis Report）

```markdown
## 辩论综合报告 — {假设标题}

### 辩论摘要
- 假设: {一句话}
- 可信度评级: highly plausible / plausible / contested / doubtful / unlikely
- 评分: 证据量{1-5} 证据质{1-5} 逻辑{1-5} 反驳{1-5} 可验证性{1-5}

### 关键不确定来源
### 最致命的怀疑
### 最有力的支持
### 辩论质量评估
```

---

## 4. verification-protocol → 研究者

### 输出：验证计划（Verification Plan）

包含：
- 假设分解（子主张表格）
- 每个子主张的验证方法 + 约束条件 + 通过标准
- 验证优先级排序

---

## 5. 循环通道：hypothesis-lab → structured-rag（反馈检索）

在辩论过程中，如果出现以下情况，允许回退到数据层进行补充检索：

**触发条件**（任一即可）：
- 辩论双方对同一组证据给出了不同解读，且分歧根源是「双方引用的数据版本不同」——需要获取原始数据澄清
- 辩论中提出了一个双方都认为相关但未被检索到的实体——需要通过 connection-explorer 探索其关联
- Frame-Lock Check 发现了一个双方都默认但从未验证的共同前提——需要通过 structured-query 检索相关数据

**反馈检索请求格式**：

```markdown
### 反馈检索请求（来自 hypothesis-lab 第 N 轮）

- 触发原因: {为什么需要回溯数据}
- 检索目标: {要查什么}
- 期望获取: {逻辑链 / 隐藏联系 / 对比数据}
- 送回: 补充检索结果将用于继续第 N+1 轮辩论
```

**使用规则**：
- 每个假设的辩论最多触发 1 次反馈检索（避免无限回溯）
- 反馈检索的结果会追加到辩论素材包中供双方引用
- Synthesizer 在综合报告中标注「辩论中补充了 N 条检索结果」

---

## 6. 循环通道：verification-protocol → hypothesis-lab（假设修正）

如果验证计划中发现某个子主张**在当前条件下完全无法验证**且该主张是致命前提：
- 验证计划可以建议**回退到 hypothesis-lab**，围绕该致命前提重新生成一个更窄的假设进行辩论
- 这不是流水线的失败——这是研究过程的内建循环

**修正请求格式**：

```markdown
### 假设修正请求（来自 verification-protocol）

- 原假设: {原假设陈述}
- 不可验证的致命前提: {具体是哪个子主张}
- 建议修正方向: {如何调整假设使其可验证}
- 新辩论范围: {修正后假设的辩论范围}
```
