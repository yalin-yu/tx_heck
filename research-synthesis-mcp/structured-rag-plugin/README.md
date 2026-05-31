# Structured RAG — 结构化 RAG 检索系统

> 不是「搜出最相似的片段」，而是「在检索时保留知识库中原有的逻辑链、隐藏联系和对弈张力」。

---

## 这是什么

一个 Cowork 插件，包含 3 个 skill + 1 个 MCP Server。为那些**知识本身带有强逻辑结构、跨实体关联、甚至内部矛盾**的场景（如城市管理数据、政策分析、行业研究）提供一套新的 RAG 范式。

**3 个 Skill：**

| Skill | 一句话 |
|-------|--------|
| `kb-builder` | 引导你把知识库按逻辑单元整理成结构化文档，标注联系与张力，批量索引 |
| `structured-query` | 接收提问，检索出完整的逻辑链，附带隐藏联系和对立张力 |
| `connection-explorer` | 在图结构中深入溯源，发现非直觉的跨实体关联 |

---

## 为什么要做这个

### 常规 RAG 对你这类数据是坏的

你的知识库不是维基百科——它有成体系的结构：**每个区域的每条数据背后都有一条推理链，不同区域之间还有比较和因果**。比如：

> 「A 区人口密度超高 → 公共服务承压 → 建议新增 12 个卫生站 → 预算缺口 200 万」
> 同时，B 区用另一种策略解决了同样的问题，而市级的白皮书假设的人口增速只有实际的一半。

这样的知识，交给常规 RAG 会发生什么：

1. **逻辑链被拦腰斩断。** 固定 512 token 窗口一切，你拿到的是「建议新增 12 个卫生站」，丢了「为什么」，LLM 答不出「这个建议靠谱吗」。
2. **隐藏联系消失了。** 「A 区的人口数据」和「B 区的卫生策略」语义上不相似，向量检索不会召回 B 区——但两个是高度可比的逻辑关系。
3. **矛盾被抹平了。** 如果只返回共识性片段，LLM 会误以为所有数据一致，不会追问「这个假设可能有问题」。
4. **不能链式调用。** 上下文是纯自然语言，没法从中提取参数传给下一个 tool——全靠 LLM 猜。

### 这个工具做什么不同的事

**不在检索层做破坏性切割。** 每份知识文档保持完整的逻辑链（数据→分析→结论），检索时整条链拉回，不截断。

**联系和矛盾是「索引时标注」的，不是「检索时猜」的。** 在入库时就标注 entity、connection、tension，检索时结构化输出这些标注——LLM 拿到的是已经识别好的联系和矛盾，不需要从零开始「理解」。

**上下文格式是可解析的。** `[entity:region:朝阳区]` `可调用: [skill:预算模拟]` 这些标注让 LLM 能精确提取参数，实现自动化的下游 tool 调用。

---

## 优势一览

### 1. 逻辑链不被打断

| 常规 RAG | Structured RAG |
|----------|---------------|
| 按 token 数切 chunk，逻辑链随机断裂 | 按知识的内在逻辑单元切分，检索时整链返回 |
| LLM 拿到孤立事实，需要自己「拼回去」 | LLM 拿到完整推理，可以直接做判断 |

### 2. 隐藏联系被显式呈现

| 常规 RAG | Structured RAG |
|----------|---------------|
| 只能找出语义相似的 chunk | 连接图遍历，能找出语义不相似但逻辑相关的实体 |
| 「A 区卫生站不够」不会关联到「B 区用了不同策略」 | connection graph 标注了 comparison 类型边，检索时一并返回 |

### 3. 对弈张力主动标注

| 常规 RAG | Structured RAG |
|----------|---------------|
| 矛盾的 chunk 可能同时被召回但 LLM 看不出来 | 入库时标注 tension（立场 A vs B、冲突维度、可验证方式） |
| 回答倾向于抹平分歧，给一个「平均」的答案 | 回答明确指出分歧和不确定区域 |

### 4. 支持下游 tool 的链式调用

| 常规 RAG | Structured RAG |
|----------|---------------|
| 返回纯自然语言，LLM 需要语义理解才能提取参数 | `[entity:]` 标注精确可解析，LLM 可以直接提取参数 |
| 不知道该调什么 tool | 上下文自带「可调用工具」建议 |

### 5. 检索-探索双模式

常规 RAG 只能「搜」，本系统提供两种交互模式：

- **检索模式（query）**：语义相似 + 结构化上下文返回
- **探索模式（explore）**：在图结构中沿边遍历，发现「我不知道我不知道」的关联

---

## 快速开始

### 安装

```bash
# 1. 安装依赖
pip install mcp chromadb networkx python-frontmatter sentence-transformers --break-system-packages

# 2. 配置 MCP Server
# 在 Cowork 或 Claude Desktop 的 MCP 配置中添加：
{
  "mcpServers": {
    "structured-rag": {
      "command": "python",
      "args": ["path/to/structured-rag-plugin/shared/server.py"],
      "env": {
        "SRAG_KB_DIR": "path/to/your/knowledge-base",
        "SRAG_VECTOR_PATH": "path/to/vector-db"
      }
    }
  }
}
```

### 使用

```
# 在 Cowork 中：
/kb-builder          # 引导你搭建知识库
/structured-query    # 查询你的知识库
/connection-explorer # 探索实体之间的隐藏联系
```

---

## 适用场景

适合这些情况：
- 知识本身有层级结构（区域→主题→论证链）
- 知识之间存在跨实体的比较、因果、引用关系
- 知识内部存在矛盾和不同立场
- 需要在检索结果基础上继续调用其他分析工具
- 数据量大但逻辑结构清晰

不适合这些情况：
- 纯 FAQ 式的问答（用常规 RAG 更简单）
- 没有内在逻辑结构的松散文档集合
- 单个文档的简单查找

---

## 项目结构

```
structured-rag-plugin/
├── CLAUDE.md
├── README.md                         # 本文件
├── shared/                           # 跨 skill 共享
│   ├── CONTEXT_FORMAT_SPEC.md        #   上下文格式规范（核心协议）
│   ├── connections_taxonomy.md       #   联系类型分类法
│   └── server.py                     #   MCP Server 实现
├── kb-builder/          # Skill 1
├── structured-query/    # Skill 2
├── connection-explorer/ # Skill 3
├── examples/sample-kb/  # 示例知识库
└── scripts/             # 辅助脚本
```

---

## 设计文档

- 上下文格式规范：[shared/CONTEXT_FORMAT_SPEC.md](shared/CONTEXT_FORMAT_SPEC.md)
- 联系类型分类法：[shared/connections_taxonomy.md](shared/connections_taxonomy.md)

---

## 许可

CC-BY-NC-4.0
