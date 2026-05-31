---
name: connection-explorer
description: 在图结构中深入探索实体之间的隐藏联系——追溯多跳因果链、发现非直觉的跨实体关联、检查对弈张力的全貌。用于检索后的深度探索，而非初始查询。
---

# Connection Explorer — 关联探索

在知识库的连接图中深入探索。不是做新的语义检索，而是在已有检索结果的基础上，沿着实体之间的边遍历，发现隐藏的多跳关联。

## 前置条件

- 知识库已通过 `kb-builder` 索引（至少两个文档入库，且标注了 connection）
- 有一个已知的实体标识（entity_id）作为探索起点——通常来自 structured-query 的检索结果

## 工作流

### 阶段 0：确定探索起点和目标

探索之前，确认：

1. **起点是什么**：从 structured-query 返回的「实体标识」中提取（如 `[entity_id:chaoyang-population-health-2025]`）
2. **探索方向是什么**：
   - 对比查询：想找和此实体可比较的其他实体
   - 因果追溯：想找导致此结论的上游原因，或此结论引发的下游影响
   - 矛盾检查：想找和此实体存在观点对立的实体
   - 全景扫描：不限定类型，全面了解关联

### 阶段 1：执行探索

调用 `mcp__structured-rag__discover_connections`：

```
entity_id: 从 structured-query 结果中提取的实体标识
depth: 1（直接关联）或 2（二度关联）
types: 根据探索方向选择 causal/comparison/contradiction/reference
```

**depth 的选择**：
- 对比查询：depth=1 通常足够
- 因果追溯：depth=2 可以看到更完整的因果链
- 矛盾检查：depth=1，再针对性深入
- 全景扫描：depth=1，然后根据结果决定是否进一步探索

### 阶段 2：解释发现

拿到连接列表后，按联系类型分组呈现：

**因果链（causal）**：追溯因果方向。如果发现多跳因果链（A → B → C），以叙事方式呈现，不要只列边。

**对比关系（comparison）**：指出哪些维度可比，哪些不可比。不要只说「两个相似」，要给出具体证据。

**矛盾关系（contradiction）**：这是最有价值的发现。呈现矛盾的来源、双方的数据基础、冲突的维度、以及如何验证。参考 `shared/CONTEXT_FORMAT_SPEC.md` 中对「对弈张力」的完整描述格式。

**引用关系（reference）**：指出谁引用了谁，引用的内容是什么。

### 阶段 3（可选）：递归探索

如果发现了一个高度相关的实体（如一个关键的矛盾方），可以以它为起点继续探索：

```
「发现了和朝阳区卫生策略存在矛盾的市级白皮书。要进一步探索市级白皮书的其他关联吗？」
```

---

## 探索模式

### 模式 A：对比探索

用户想知道「A 和 B 有什么不同」。调用 discover_connections(entity_id=A, types=["comparison"])，按可比维度展开。

### 模式 B：因果追溯

用户想知道「为什么会这样」或「这会导致什么」。调用 discover_connections(entity_id=X, types=["causal"], depth=2)，沿因果方向展开。

### 模式 C：矛盾全貌

用户想知道「有哪些观点和这个不一样」。调用 discover_connections(entity_id=X, types=["contradiction"])，列出所有矛盾方及其冲突维度。

### 模式 D：全景探索

用户想全面了解一个实体的关联网络。调用 discover_connections(entity_id=X, depth=1)，按类型分组呈现，然后让用户决定深入哪个方向。

---

## 与 structured-query 的关系

| | structured-query | connection-explorer |
|---|---|---|
| 搜索方式 | 语义检索（embedding） | 图遍历（graph） |
| 输入 | 自然语言问题 | 精确的 entity_id |
| 输出 | 结构化上下文（逻辑链+联系+张力） | 连接列表 |
| 使用时机 | 用户有初始问题 | 已有检索结果，想深入 |

两个 skill 配合使用：先 structured-query 找到入口，再 connection-explorer 深度探索。

---

## 参考规范

- 上下文格式：`shared/CONTEXT_FORMAT_SPEC.md`
- 联系分类：`shared/connections_taxonomy.md`
- 探索模式：`connection-explorer/references/exploration_patterns.md`
