# 质性研究工具全链路

> 两个插件、七个 Skill——把原始材料织成知识网络，用对立辩论推敲假设，输出可执行的验证路线图。

---

## 一句话概述

从「我有一堆材料」到「我有一个可以放出去接受检验的结论」的完整质性研究工具链。数据层负责结构化检索与关联发现，分析层负责模式识别、假设辩论与验证指引。两层通过共享协议通信，既可独立使用，也可由编排器串联为端到端流水线。

---

## 快速开始

### 前提

1. Python 3.10+，安装依赖：`pip install chromadb networkx python-frontmatter sentence-transformers --break-system-packages`
2. 在 Cowork 中加载本插件
3. 配置 structured-rag 的 MCP Server（见 `structured-rag-plugin/shared/server.py`）

### 使用

```
# 第一步：搭建知识库
/kb-builder
→ 我有一批政策文件和统计报告，按区域和主题组织

# 第二步：检索（可直接用，也可作为后续分析的输入）
/structured-query 「朝阳区要不要增加社区卫生站？」

# 第三步：发现模式
/evidence-mapping
→ 帮我扫描核心城区卫生服务扩容相关的证据模式

# 第四步：辩论假设
/hypothesis-lab
→ 对「扩建比提效更能降低候诊时间」做辩论

# 第五步：生成验证计划
/verification-protocol
→ 基于辩论结果，生成验证计划

# 或者，一键全链路：
/synthesis-pipeline 「核心城区卫生服务扩容的最优策略」
```

---

## 应用场景

- **公共政策比较研究**：多区域同一类政策的横向对比和策略评估
- **数据与结论偏差溯源**：发现统计口径矛盾、前提假设冲突、利益立场偏差
- **社会科学假设检验**：从材料中系统生成和推敲可验证的研究假设
- **跨学科案例比较**：教育、城市规划、公共卫生等领域的多案例研究

---

## 相关文档

- [全链路说明文档](docs/FULL_CHAIN_OVERVIEW.md)
- [Mock 演示：完整研究实录](docs/mock-demo/FULL_CHAIN_DEMO.md)
- [路演 PPT](docs/路演PPT_质性研究工具全链路.pptx)

---


## 这解决了什么问题

质性研究者面对大量非结构化文本（政策文件、访谈记录、统计报告、案例研究）时，有三个绕不开的卡点：

**卡点 1：材料组织的碎片化。** 50+ 份文件分布在多个区域多个主题上，靠文件夹命名和记忆串联——逻辑链在切换文件时断裂，系统性地发现模式需要数周手工工作。

**卡点 2：假设推敲的单视角。** 和同事讨论，但你们共享同样的前提假设——看不出来自己的推理跳跃。一个人很难同时从「支持」和「反对」两个方向完整思考同一个假设。

**卡点 3：验证设计的盲区。** 凭经验「去验证一下」，但经验有时正是偏见来源。不知道哪里容易出错，不知道哪个验证步骤优先级最高。

本工具链提供的不是搜索引擎——是能帮你发现矛盾、推敲假设、规划验证的研究伙伴。

---

## 双层架构

```
┌─────────────────────────────────────────────────────┐
│  分析层 · research-synthesis                        │
│                                                     │
│  evidence-mapping ──→ hypothesis-lab               │
│  (模式发现)            (乐观派 vs 怀疑派辩论)        │
│         │                      │                    │
│         └──────→ verification-protocol ←───────────┘│
│                   (验证计划 + 约束标注)               │
│                         │                            │
│              synthesis-pipeline (编排)               │
├─────────────────────────────────────────────────────┤
│  数据层 · structured-rag                            │
│                                                     │
│  kb-builder ──→ structured-query                   │
│  (知识库搭建)    (结构化检索)                        │
│         │              │                             │
│         └──→ connection-explorer ←──────────────────│
│               (关联探索)                              │
└─────────────────────────────────────────────────────┘
```

---

## 七个 Skill 速览

### 数据层

| Skill | 一句话 | 什么时候用 |
|-------|--------|-----------|
| `kb-builder` | 引导将原始材料按逻辑单元整理，标注实体、联系与张力，批量索引 | 「我要把这些报告和文件做成可检索的知识库」 |
| `structured-query` | 语义检索 + 图遍历，返回完整逻辑链、隐藏联系和对弈张力 | 「查一下 X 区域 Y 主题的数据和结论」 |
| `connection-explorer` | 在连接图中 BFS 探索，发现语义不相似但逻辑相关的实体 | 「这个结论和哪些其他结论有关联？」 |

### 分析层

| Skill | 一句话 | 什么时候用 |
|-------|--------|-----------|
| `evidence-mapping` | 扫描检索结果，识别矛盾/趋同/空白/级联/异常五类模式 | 「我有一堆数据，里面有什么值得研究的？」 |
| `hypothesis-lab` | 乐观派和怀疑派两个 Agent 围绕假设展开四轮辩论 | 「这个假设靠谱吗？反方论据在哪？」 |
| `verification-protocol` | 分解假设为子主张，标注四类约束，输出可执行验证计划 | 「好，怎么系统地验证它？」 |
| `synthesis-pipeline` | 编排上述六个 Skill 的完整流水线 | 「从头到尾帮我分析一个研究问题」 |

---

## 核心机制

### 结构化检索：不切断逻辑链

常规 RAG 按 token 数固定切块 → 数据→分析→结论拦腰斩断 → LLM 拿到孤立的片段。本工具在索引时按逻辑单元切分，在知识文档的 frontmatter 中标注实体间的因果、对比、矛盾、引用关系，检索时整条逻辑链拉回，连接图自动发现隐藏联系，对弈张力显式输出。

### 对立辩论：两个 Agent，四轮交锋

不是让一个 LLM「列几条优缺点」。乐观派和怀疑派是两个独立的 Agent——各有角色设定、核心信念、论证风格和禁止行为清单。辩论按四轮制执行：开场陈述 → 交叉质询 → 证据对质 → 综合裁定。最终由 debate_synthesizer 做五维度结构性评估，给出可信度评级，但不「选边站」——标注不确定性比给结论更重要。

### 验证指引：不只 checklist，是约束分类法

将假设分解为可独立验证的子主张，为每个主张选择验证方法，然后标注四类约束：数据可得性（缺失/口径/时效）、因果推断陷阱（相关≠因果/反向因果/遗漏变量）、利益相关偏差（来源立场/未验证）、方法论局限（外部效度/样本量/测量误差）。按致命性排序——先验证「如果这个错了全错」的核心前提。

---

## 共享协议

两层之间和 Skill 之间通过四个协议通信：

| 协议 | 所在位置 | 作用 |
|------|---------|------|
| `CONTEXT_FORMAT_SPEC.md` | structured-rag-plugin/shared/ | 检索输出的结构化上下文格式 |
| `debate_protocol.md` | shared/ | 四轮辩论规则 + 各方角色与禁止行为 |
| `verification_constraints.md` | shared/ | 验证约束分类法 + 标注符号体系 |
| `handoff_schemas.md` | shared/ | Skill 间数据交付格式 |

---

## 项目结构

```
research-synthesis-mcp/
├── CLAUDE.md                                 # 项目指引
├── README.md                                 # 本文件
│
├── structured-rag-plugin/                    # 数据层插件
│   ├── kb-builder/                           #   Skill: 知识库搭建
│   ├── structured-query/                     #   Skill: 结构化查询
│   ├── connection-explorer/                  #   Skill: 关联探索
│   ├── shared/                               #   上下文格式规范 + MCP Server
│   └── examples/sample-kb/                   #   示例知识库
│
├── evidence-mapping/                         # Skill: 模式发现
│   └── agents/pattern_analyst_agent.md       #   五类模式识别 Agent
│
├── hypothesis-lab/                           # Skill: 假设辩论
│   ├── agents/optimist_agent.md              #   乐观派 Agent
│   ├── agents/skeptic_agent.md               #   怀疑派 Agent
│   ├── agents/debate_synthesizer_agent.md    #   辩论综合 Agent
│   └── examples/                             #   辩论实例
│
├── verification-protocol/                    # Skill: 验证指引
│   ├── references/verification_checklist.md  #   验证检查清单
│   └── examples/                             #   验证计划实例
│
├── synthesis-pipeline/                       # Skill: 编排器
│   └── agents/pipeline_orchestrator_agent.md #   流水线编排 Agent
│
└── shared/                                   # 跨 Skill 共享
    ├── debate_protocol.md                    #   辩论协议
    ├── verification_constraints.md           #   验证约束分类法
    └── handoff_schemas.md                    #   交付协议
```

---


## 许可

CC-BY-NC-4.0
