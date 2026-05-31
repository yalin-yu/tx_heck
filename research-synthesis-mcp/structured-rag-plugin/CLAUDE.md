# CLAUDE.md

本文件为 Claude Code 在本仓库中工作提供指引。

---

## 项目概述

Structured RAG Plugin —— 一个 Cowork 插件，用结构化的方式做 RAG。核心目标不是「搜出最相似的片段」，而是「在检索时保留知识库中原有的逻辑链、隐藏联系和对弈张力，并以统一的上下文格式输出，支持下游 tool/skill 的链式调用」。

## 插件结构

```
structured-rag-plugin/
├── .claude-plugin/plugin.json        # 插件元数据
├── CLAUDE.md                         # 本文件
├── README.md                         # 项目说明（为什么做、优势）
├── shared/                           # 跨 skill 共享
│   ├── CONTEXT_FORMAT_SPEC.md        #   核心：上下文格式规范（协议）
│   ├── connections_taxonomy.md       #   联系类型与张力分类法
│   └── server.py                     #   MCP Server 实现
├── kb-builder/                       # Skill 1：知识库搭建
│   ├── SKILL.md                      #   入口：建库工作流
│   ├── references/                   #   参考文档
│   ├── templates/                    #   知识文档模板
│   └── examples/                     #   示例
├── structured-query/                 # Skill 2：结构化查询
│   ├── SKILL.md                      #   入口：查询工作流
│   ├── references/                   #   参考文档
│   └── examples/                     #   示例
├── connection-explorer/              # Skill 3：关联探索
│   ├── SKILL.md                      #   入口：关联探索工作流
│   ├── references/                   #   参考文档
│   └── examples/                     #   示例
├── examples/sample-kb/               # 示例知识库
└── scripts/                          # 辅助脚本
```

## 三个 Skill 的职责边界

| Skill | 做什么 | 不做什么 |
|-------|--------|---------|
| `kb-builder` | 引导用户结构化知识库、设计 frontmatter 元数据、标注联系与张力、批量索引 | 不处理查询、不探索关联 |
| `structured-query` | 接收自然语言查询、调用 MCP 检索、返回结构化上下文、解读隐藏联系与张力 | 不做深度图遍历、不索引文档 |
| `connection-explorer` | 在图结构中深入探索实体间关联、追溯多跳关系、发现非直觉联系 | 不做语义检索、不索引文档 |

## 核心设计原则

1. **逻辑单元优先**：按知识的内在逻辑切分（数据→分析→结论），不按 token 数盲切
2. **联系显式化**：隐藏联系和矛盾不是靠 LLM 「悟」，而是索引时标注、检索时结构化输出
3. **格式即协议**：上下文格式既是给人读的，也是给机器解析的，支持精确的参数提取和链式调用
4. **数据先行，搜索填空**：有结构化索引时优先用索引，语义搜索只用来填索引覆盖不到的缺口

## 工作约定

- **中文优先**：CLAUDE.md、README、skill 文档、模板都用中文；代码注释可以用英文
- **先讨论再动手**：结构变动前先对齐方案
- **协议先于实现**：CONTEXT_FORMAT_SPEC.md 是所有实现的唯一真相来源

## 相关资源

- 上下文格式规范：`shared/CONTEXT_FORMAT_SPEC.md`
- 联系类型分类法：`shared/connections_taxonomy.md`
