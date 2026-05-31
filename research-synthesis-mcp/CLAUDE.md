# CLAUDE.md

本文件为 Claude 在 research-synthesis-plugin 仓库中工作提供指引。

---

## 项目概述

Research Synthesis Plugin —— 在 `structured-rag-plugin`（数据层）之上构建的研究综合层。不做数据摄入和检索——那些由下层负责。本插件专注于**从检索结果中发现模式、生成假设、组织辩论、指引验证**。

**v0.2.0 关键更新**：
- 乐观派/怀疑派 agent 增加让步纪律机制——反驳评分（1-5）、不让步规则、连续让步告警、Frame-Lock 检测
- evidence-mapping 增加多视角分析步骤——制度/利益相关/认知/方法论/时间/空间六种理论透镜
- 验证协议增加"解读约束"类别——标注材料多义性、理论依赖解读、研究者位置效应
- 辩论综合报告增加让步记录和 Frame-Lock 审计
- 交付协议增加循环通道——辩论中可以回溯数据层补充检索
- 流水线编排器增加自适应检查点（FULL/SLIM/MANDATORY）
- hypothesis-lab 增加多假设比较步骤

## 双层架构

```
┌─────────────────────────────────────────┐
│  research-synthesis-plugin (分析层)      │
│  evidence-mapping → hypothesis-lab      │
│  → verification-protocol                │
│  ┌─────────────────────────────────┐    │
│  │ synthesis-pipeline (编排层)     │    │
│  └─────────────────────────────────┘    │
├─────────────────────────────────────────┤
│  structured-rag-plugin (数据层)          │
│  kb-builder → structured-query          │
│  → connection-explorer                  │
└─────────────────────────────────────────┘
```

## 四个 Skill 的职责边界

| Skill | 输入 | 做什么 | 输出 | 不做什么 |
|-------|------|--------|------|---------|
| `evidence-mapping` | structured-query 返回的上下文 | 发现跨实体的证据模式、评估证据强度、标记值得形成假设的模式 | 模式报告 + 候选假设列表 | 不生成假设、不辩论、不验证 |
| `hypothesis-lab` | 候选假设 + 知识库上下文 | 构造乐观派/怀疑派两个 agent，让它们围绕每个假设辩论 | 辩论综合报告（包含各方论点论据 + 证据评级） | 不做检索、不指引验证 |
| `verification-protocol` | 辩论综合报告 | 基于辩论结果生成验证路径：需要验证什么、怎么验证、有什么约束 | 验证计划 + 约束清单 | 不执行验证、不收集新数据 |
| `synthesis-pipeline` | 用户的研究目标 | 编排上述三个 skill 的串联：模式→假设→辩论→验证 | 完整的端到端研究综合流程 | 不做实质性分析工作 |

## 核心设计原则

1. **分层不耦合**：即使没有 research-synthesis-plugin，structured-rag-plugin 也可以独立使用。上层依赖下层的输出格式，但不依赖下层的内部实现。
2. **辩论生成理解**：假设不是凭空产生的——是 pattern-discovery 从数据中发现的模式催生的。乐观派和怀疑派的辩论不是在「猜」，而是在「用不同视角解读同一组证据」。
3. **验证指引而非验证执行**：本插件告诉研究者「怎么验证」而不是代劳——因为很多验证需要实地调研、新数据收集、或专业知识判断。
4. **协议先行**：所有 skill 之间的通信都依赖 shared 目录下的协议文件。

## 工作约定

- **中文优先**：CLAUDE.md、README、skill 文档、agent 定义都用中文
- **协议先于实现**：每个 skill 的输出格式必须在 shared/handoff_schemas.md 中定义
- **Agent 有角色不越界**：每个 agent 有明确的 Phase Boundary，不能「帮忙」做下游的事

## 下层依赖

本插件依赖 `structured-rag-plugin` 提供：
- `structured-query` skill → 返回结构化上下文（含逻辑链、联系、张力）
- `connection-explorer` skill → 探索实体间隐藏联系

下层插件的输出格式见 `structured-rag-plugin/shared/CONTEXT_FORMAT_SPEC.md`。
