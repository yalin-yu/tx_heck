# 索引策略指南

本文档为 `kb-builder` skill 执行者提供知识库索引的策略。

---

## 1. 一次索引 vs 逐步索引

**一次索引**（适合小库，< 20 个文档）：
- 批量写好所有文档
- 逐个 index_document
- 最后做一次 discover_connections 检查连通性

**逐步索引**（适合大库，> 20 个文档）：
- 先索引核心文档（3-5 个高优先级的）
- 验证检索效果
- 再索引剩余文档
- 每批次后检查 connection graph 的连通性

---

## 2. 索引顺序

按「依赖关系」排序：先索引被引用的文档（祖先节点），再索引引用他人的文档（后代节点）。

如果你的知识库有这样一条 chain_id 引用链：
```
市级白皮书 → 朝阳区人口数据 → 朝阳区卫生站分析 → 朝阳区预算建议
```

索引顺序应该是：市级白皮书 → 朝阳区人口数据 → 朝阳区卫生站分析 → 朝阳区预算建议

因为 index_document 在添加 connection 边时会检查 target 节点是否存在（不存在则创建空节点）。虽然后续索引会回填信息，但按依赖顺序索引可以保证图在每一步都是完整的。

---

## 3. 验证索引质量

每批索引后：
1. 查 `indexer.get_stats()`，确认 chunks、nodes、edges 数量符合预期
2. 挑一个你最关心的查询，调 query_knowledge_base，检查返回的上下文
3. 重点验证：
   - 逻辑链完整度是否正确
   - 隐藏联系是否出现
   - 对弈张力是否出现
   - entity 标注是否可解析

---

## 4. 常见问题

### Q: 索引后检索不到预期的文档怎么办？

A: 检查 query 参数是否过度限定（region/topic 过滤是否太严格）、embedding 质量（换一个查询词试试）、日志中是否有解析错误。

### Q: connection 标注了但没有出现在检索结果中怎么办？

A: connection 只有在命中的 chain 和 target chain 都在图里时才会被 traversed。确认 target chain 已被索引。

### Q: 一个 region 下有很多 topic，需要都拆成单独文档吗？

A: 是的。但只要它们的 chain_id 都在同一个 region 下，检索时用 region filter 就能批量召回。

---

## 5. 更新和删除

当前版本不支持增量更新和删除（需要重建整个索引）。对同一 chain_id 的文档重新索引时会覆盖旧 chunk，但 connection 边会累加。如果 frontmatter 中的 connections 变了，需要手动清理图。
