# kb-builder 使用示例

## 场景：为城市管理数据搭建知识库

### 初始状态

用户有：
- 3 个区的统计数据（Excel 格式）
- 1 份市级规划文件（PDF）
- 各区的年度分析报告（Word 格式）

目标：将以上数据整理为 Structured RAG 可查询的知识库。

### 阶段 0：理解数据结构

Claude 和用户确认：

1. **主组织维度**：按「区域」组织（朝阳区、海淀区、丰台区 + 全市级别）
2. **主题覆盖**：人口、公共服务（主要是卫生站）、交通治理、财政预算
3. **逻辑链**：多数文档遵循「数据→分析→建议」结构，但有些只有数据没有分析（如统计年鉴原始表）

### 阶段 1：设计 frontmatter 模型

```yaml
region: 朝阳区          # 取值集合: 朝阳区|海淀区|丰台区|全市
topic: 人口与公共服务    # 取值集合: 人口与公共服务|交通治理|财政预算|综合规划
chain_id: chaoyang-population-health-2025  # 格式: {region}-{topic}-{year}
```

用户确认后，开始试写第一份。

### 阶段 2：试写「朝阳区人口与公共服务」

就一份文档，结构如下：

```markdown
---
region: 朝阳区
topic: 人口与公共服务
chain_id: chaoyang-population-health-2025
connections:
  - type: comparison
    target: haidian-health-config-2025
    ...
---

### [数据层] 人口密度现状
...
### [分析层] 公共服务承压分析
...
### [结论层] 扩建建议与预算
...
```

用户审阅后确认：
- 数据层：OK，密度和增速数据准确
- 分析层：OK，但「1% vs 2.1%」的假设差异需要标注为 tension
- 结论层：OK，预算数字需要验证

### 阶段 3：标注联系与张力

在写第三份文档（市级白皮书）时，发现了三方之间的交叉关联：

```
市级白皮书(1%假设) ──引用──→ 朝阳区(结论需要扩建)
     │                            │
     │ 引用                       │ 矛盾
     ↓                            ↓
 海淀区(效率策略) ←──比较── 朝阳区(扩建策略)
```

在三份文档的 frontmatter 中分别标注：
- 朝阳区 → 标注与海淀的 comparison 和与白皮书的 contradiction
- 海淀区 → 标注与朝阳的 comparison 和与白皮书的 reference
- 白皮书 → 标注与朝阳区的 reference 和内置的 tension（假设偏差）

### 阶段 4-5：批量生成和索引

三份文档生成后，逐个 index：

```
索引: chaoyang-population-health.md → 3 chunks, 3 edges
索引: haidian-health-config.md → 3 chunks, 2 edges
索引: city-planning-white-paper.md → 3 chunks, 2 edges

知识库总计: 9 chunks, 3 节点, 7 边
```

### 验证

用 `structured-query` 执行查询测试：

> 查询：「朝阳区要不要增加卫生站？」

返回上下文包含：
- 朝阳区完整逻辑链 ✓
- 与海淀区的 comparison 联系 ✓
- 与白皮书的 contradiction 张力 ✓
- 建议对比查询 ✓

验证通过。
