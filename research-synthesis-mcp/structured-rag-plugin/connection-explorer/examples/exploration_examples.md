# connection-explorer 使用示例

## 场景：深入探索知识库中的关联

知识库中有三份文档（朝阳区人口健康、海淀区卫生配置、市级白皮书）。

---

## 示例 1：对比探索

**起点**：structured-query 返回的结果中 `[entity_id:chaoyang-population-health-2025]`

**调用**：`discover_connections(entity_id="chaoyang-population-health-2025", types=["comparison"])`

**返回**：
```
### ↔ [comparison] (1 条)
- `chaoyang-population-health-2025` → `haidian-health-config-2025`: 两区人口密度相近但卫生站配置策略相反 (置信度: high)
```

**解读**：这个关系不是语义检索能发现的（「扩建策略」和「效率策略」语义上不相似），但连接图标注了它们之间的 comparison 边。用户可以考虑对比两个区的策略。

---

## 示例 2：因果追溯（depth=2）

**起点**：`chaoyang-population-health-2025`

**调用**：`discover_connections(entity_id="chaoyang-population-health-2025", types=["causal"], depth=2)`

**返回**：
```
### → [causal] (1 条)
- `chaoyang-population-health-2025` → `chaoyang-traffic-2025`: 人口密度高推高通勤需求 (置信度: high)
```

**解读**：这里只有直接因果关联（人口→交通）。如果 chaoyang-traffic-2025 有更深的因果链（如交通→物流成本→商业竞争力），depth=2 会在第二轮 BFS 中把它们拉进来。

**提问方向**：「人口增长不只影响卫生，还影响交通——要不要一起看？」

---

## 示例 3：矛盾全貌

**起点**：`chaoyang-population-health-2025`

**调用**：`discover_connections(entity_id="chaoyang-population-health-2025", types=["contradiction"], depth=1)`

**返回**：
```
### ⚡ [contradiction] (1 条)
- `chaoyang-population-health-2025` → `city-planning-white-paper-2025`: 市级假设人口增速1%与实际2.1%矛盾 (置信度: high)
```

**解读**：这是知识库中最严重的张力。白皮书不仅是「数据来源」——它是政策审批的依据。朝阳区的结论（需要扩建）和白皮书的结论（不需要扩建）在根上就矛盾了。

**提问方向**：「这个矛盾影响的不只是预算审批——白皮书引用的 1% 假设可能本身就是错的。要我进一步探索白皮书的其他关联吗？」

---

## 示例 4：全景扫描

**起点**：`chaoyang-population-health-2025`

**调用**：`discover_connections(entity_id="chaoyang-population-health-2025", depth=1)`

**返回**：
```
### → [causal] (1 条)
- chaoyang-population-health-2025 → chaoyang-traffic-2025 (high)

### ↔ [comparison] (1 条)
- chaoyang-population-health-2025 → haidian-health-config-2025 (high)

### ⚡ [contradiction] (1 条)
- chaoyang-population-health-2025 → city-planning-white-paper-2025 (high)
```

**Claude 的跟进**：

> 朝阳区人口健康数据有三条隐藏关联：
> - **因果链**：影响了交通治理（人口→通勤压力）
> - **对比链**：和海淀区形成策略对比（扩建 vs 提效）
> - **矛盾链**：和市级白皮书存在前提假设冲突
>
> 这三个方向都值得深入。你想先看哪一个？

---

## 探索的价值

这三个示例中，connection-explorer 做的事情是常规 RAG **完全做不到的**：

1. 语义检索不会返回「和朝阳区人口数据不相似的交通治理数据」
2. 语义检索不会返回「和朝阳区扩建建议用词相反的效率策略」
3. 语义检索不会主动识别「矛盾」并将矛盾双方同时呈现

这些都是**索引时标注、图中遍历、探索时呈现**的结果——不是检索时靠语义相似度「猜」出来的。
