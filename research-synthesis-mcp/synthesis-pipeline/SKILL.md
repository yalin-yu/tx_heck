---
name: synthesis-pipeline
description: 研究综合流水线编排器——串联 evidence-mapping → hypothesis-lab → verification-protocol 三个 skill，实现从数据到可验证结论的完整推理链。不自己做分析，只做调度和状态追踪。
---

# Synthesis Pipeline — 研究综合流水线

轻量级编排器。协调 evidence-mapping、hypothesis-lab、verification-protocol 三个 skill 的执行——检测阶段、推荐模式、调度 skill、管理过渡、追踪状态。

## 前置条件

- `structured-rag-plugin` 已安装并索引知识库
- `research-synthesis-plugin` 的四个 skill 已加载

## 流水线阶段

| 阶段 | 名称 | 调度 | 交付物 |
|------|------|------|--------|
| 1 | EVIDENCE MAPPING | `evidence-mapping` | 模式报告 + 候选假设列表 |
| 2 | HYPOTHESIS LAB | `hypothesis-lab` | 辩论综合报告（含可信度评级） |
| 3 | VERIFICATION | `verification-protocol` | 验证计划 + 约束清单 |

## 触发条件

用户请求类似：
- 「帮我系统分析这个问题」
- 「从数据中找出值得研究的假设并验证」
- `/synthesis-pipeline 「核心城区卫生服务的最优策略」`

### 非触发场景

| 场景 | 应使用的 Skill |
|------|---------------|
| 只想查数据 | `structured-query`（在 structured-rag 中） |
| 只想看实体间关联 | `connection-explorer`（在 structured-rag 中） |
| 只想发现模式 | `evidence-mapping`（单独调用） |
| 只想辩论一个假设 | `hypothesis-lab`（单独调用） |
| 只想做验证计划 | `verification-protocol`（单独调用） |

---

## 编排器工作流

### 步骤 1：入口检测

```
分析用户输入：
1. 用户是否已有明确的假设？
   - 有 → 跳过 Stage 1，从 Stage 2 开始
   - 没有 → 从 Stage 1 开始
2. 用户是否已经完成辩论？
   - 有 → 从 Stage 3 开始
```

### 步骤 2：阶段执行

```
Stage 1: 调用 evidence-mapping
  → 输入：用户的研究问题
  → 输出：模式报告 + 候选假设（含多视角分析）

  ⏸ 检查点：模式报告 review [MANDATORY]
  - 展示发现的模式数量和类型、多义模式
  - 用户可以选择哪些模式进入辩论
  - 用户可以要求重新扫描（调整范围或视角）

Stage 2: 调用 hypothesis-lab
  → 输入：Stage 1 选定的候选假设
  → 输出：辩论综合报告 + (可选) 多假设比较报告

  ⏸ 检查点：辩论结果 review [条件 MANDATORY]
  - 展示可信度评级
  - 展示关键不确定来源
  - 如果辩论了多个假设 → 展示多假设比较
  - 如果评级为 unlikely 或 doubtful → MANDATORY 确认是否继续
  - 用户决定是否继续到验证

Stage 3: 调用 verification-protocol
  → 输入：Stage 2 的辩论综合报告（含多假设比较、Frame-Lock 审计、让步记录）
  → 输出：验证计划

  ⏸ 检查点：验证计划 review
  - 用户可以要求调整验证方法或优先级
```

### 步骤 3：阶段过渡

每完成一个阶段：
1. 将交付物传递给下一阶段
2. 展示该阶段的摘要
3. **主动提示并等待用户确认**后再继续

---

## 检查点规则

- Stage 1 和 Stage 2 之间：用户**必须**确认哪些假设进入辩论
- Stage 2 和 Stage 3 之间：如果可信度评级为 unlikely 或 doubtful——提示用户是否仍然要继续验证（防止在显然不可靠的假设上浪费精力）
- 用户可以在任何检查点暂停，要求回退上一阶段重做

---

## Agent

| Agent | 角色 | 文件 |
|-------|------|------|
| pipeline_orchestrator_agent | 编排器：检测阶段、调度 skill、管理过渡 | `agents/pipeline_orchestrator_agent.md` |

---

## 与 academic-pipeline 的关系

本插件在结构上参考了 academic-research-skills 的 `academic-pipeline`，但功能范围更窄：

| | academic-pipeline | synthesis-pipeline |
|---|---|---|
| 编排 skill 数 | 4（deep-research, academic-paper, academic-paper-reviewer, + 内部 agent） | 3（evidence-mapping, hypothesis-lab, verification-protocol） |
| 阶段数 | 10 | 3 |
| 完整性门禁 | 有（完整性验证） | 无（验证由使用者执行） |
| 适用范围 | 学术论文从研究到发表 | 从数据中生成和推敲假设 |

---

## 参考规范

- 交付格式：`shared/handoff_schemas.md`
