---
region: 海淀区
topic: 卫生资源配置
chain_id: haidian-health-config-2025
connections:
  - type: comparison
    target: chaoyang-population-health-2025
    note: 两区人口密度相近但卫生站配置策略相反，海淀侧重效率提升、朝阳侧重扩建
    confidence: high
  - type: reference
    target: city-planning-white-paper-2025
    note: 海淀区的现有设施利用率数据印证了白皮书「效率提升优先」的政策导向
    confidence: medium
tensions:
  - title: 扩建 vs 提效——两种策略的根本分歧
    side_a: 朝阳区主张扩建12个卫生站，解决人均服务量超标问题
    side_b: 海淀区主张提升现有设施利用率，认为扩建不一定解决候诊时间问题
    conflict_dimension: 方法论
    verifiable_by: 试点两种方案，用候诊时间中位数作为核心指标对比
    severity: high
---

# 海淀区 · 卫生资源配置

> 最后更新: 2025-12
> 数据来源: 2025年区卫生局效率评估报告

### [数据层] 人口与设施概况

海淀区常住人口 310 万，人口密度 7,200 人/km²，与朝阳区基本持平。现有社区卫生站 49 个，每站平均服务 6.3 万人，同样超国标。过去三年人口年均增速 1.7%，略低于朝阳区。

关键实体: [entity:region:海淀区], [entity:metric:人口密度], [entity:value:7200人/km²], [entity:facility:社区卫生站], [entity:value:49站]

---

### [分析层] 效率优先策略

与朝阳区不同，海淀区选择了**提高现有设施利用率**而非扩建。

实施措施：
- 优化分诊流程，候诊中位数从 2023 年的 41 分钟降至 2025 年的 27 分钟（下降 34%）
- 引入远程问诊，分流了约 18% 的非必要线下就诊
- 调整排班制度，高峰时段就诊能力提升 22%

**关键发现**: 海淀区的策略证明了「候诊时间」与「每站服务人口」不完全线性相关——管理优化可以在不增加站数的情况下显著改善体验。

推导依据: 2023 基线数据 → 三项措施实施 → 2025 效果评估
关键实体: [entity:metric:候诊时间], [entity:value:27min], [entity:metric:远程问诊分流率], [entity:value:18pct]

---

### [结论层] 策略建议

**朝阳区方案（扩建为主）**与**海淀区方案（提效为主）**代表两种治理哲学。建议：
1. 两区开展对照试点：朝阳区一期扩建 4 站，海淀区继续提效 12 个月
2. 以候诊时间中位数为核心 KPI 做对比评估
3. 无论哪种策略胜出，另一区可在 12 个月后跟进

关联结论: → 可对比 [entity_id:chaoyang-population-health-2025]
可调用工具: [skill:对照试点设计] [skill:预算模拟]
