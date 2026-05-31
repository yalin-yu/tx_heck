"""
Structured RAG MCP Server

A Model Context Protocol server for the Structured RAG system.
Provides three tools: query_knowledge_base, index_document, discover_connections.

Architecture:
  - ChromaDB for vector storage (semantic retrieval)
  - networkx for connection graph (relationship traversal)
  - sentence-transformers for embeddings
  - python-frontmatter for markdown parsing
"""

import json
import os
import re
import logging
from pathlib import Path
from typing import Any

import chromadb
import networkx as nx
import frontmatter

from mcp.server import Server, NotificationOptions
from mcp.server.models import InitializationCapabilities
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# ---------------------------------------------------------------------------
# Configuration (via environment variables)
# ---------------------------------------------------------------------------

KNOWLEDGE_BASE_DIR = os.environ.get("SRAG_KB_DIR", "./knowledge_base")
VECTOR_DB_PATH = os.environ.get("SRAG_VECTOR_PATH", "./chroma_db")
EMBEDDING_MODEL = os.environ.get("SRAG_EMBEDDING_MODEL", "all-MiniLM-L6-v2")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("structured-rag")

# ---------------------------------------------------------------------------
# Embedding Provider (lazy-loads sentence-transformers)
# ---------------------------------------------------------------------------

class EmbeddingProvider:
    def __init__(self, model_name: str = EMBEDDING_MODEL):
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            logger.info(f"Loading embedding model: {self.model_name}")
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed(self, texts: list[str]) -> list[list[float]]:
        return self.model.encode(texts).tolist()


# ---------------------------------------------------------------------------
# Markdown Parser — extracts structured chunks from knowledge documents
# ---------------------------------------------------------------------------

SECTION_RE = re.compile(r"^###\s*\[(数据层|分析层|结论层)\]\s*(.+)$", re.MULTILINE)
ENTITY_RE = re.compile(r"\[entity:([^\]]+)\]")
TOOL_SUGGESTION_RE = re.compile(r"\[(skill|mcp):([^\]]+)\]")


def parse_document(content: str) -> dict:
    """Parse a structured knowledge-base markdown document.

    Returns:
        { meta: {...frontmatter...}, chunks: [...], connections: [...], tensions: [...] }
    """
    post = frontmatter.parse(content)
    meta = dict(post.metadata)

    chunks = []
    # Split on ### [层级] 标题
    sections = SECTION_RE.split(post.content)
    # sections = ['', '数据层', '标题', '内容...', '分析层', '标题', '内容...', ...]
    i = 1
    while i + 2 < len(sections):
        section_type = sections[i]
        section_title = sections[i + 1].strip()
        section_body = sections[i + 2].strip()

        entities = ENTITY_RE.findall(section_body)
        tool_suggestions = [
            {"type": m[0], "name": m[1]}
            for m in TOOL_SUGGESTION_RE.findall(section_body)
        ]

        chunks.append({
            "section": section_type,
            "title": section_title,
            "content": section_body,
            "entities": entities,
            "tool_suggestions": tool_suggestions,
        })
        i += 3

    return {
        "meta": meta,
        "chunks": chunks,
        "connections": meta.get("connections", []),
        "tensions": meta.get("tensions", []),
    }


# ---------------------------------------------------------------------------
# Context Builder — assembles the structured context markdown
# ---------------------------------------------------------------------------

def build_structured_context(
    doc: dict,
    query_score: float,
    discovered_connections: list[dict] | None = None,
    discovered_tensions: list[dict] | None = None,
) -> str:
    """Build the structured context markdown from a parsed document + discovered links."""
    meta = doc["meta"]
    region = meta.get("region", "未知")
    topic = meta.get("topic", "未知")
    chain_id = meta.get("chain_id", "")

    found_sections = {c["section"] for c in doc["chunks"]}
    completeness = "完整" if len(found_sections) >= 3 else "部分"
    total = len(doc["chunks"])

    lines = [
        f"## 检索结果 · {region} · {topic}",
        "",
        "### 元信息",
        f"- 区域/领域: {region}",
        f"- 主题: {topic}",
        f"- 逻辑链完整度: {completeness} ({len(found_sections)}/{total} 段)",
        f"- 检索得分: {query_score:.3f}",
        f"- 实体标识: [entity_id:{chain_id}]",
        "",
        "---",
        "",
    ]

    # Sections
    for chunk in doc["chunks"]:
        lines.append(f"### [{chunk['section']}] {chunk['title']}")
        lines.append(chunk["content"])
        lines.append("")
        if chunk["entities"]:
            entities_str = ", ".join(f"[entity:{e}]" for e in chunk["entities"])
            lines.append(f"关键实体: {entities_str}")
        lines.append("")

    # Connections (document-native + graph-discovered)
    all_connections = list(doc.get("connections", []))
    if discovered_connections:
        all_connections.extend(discovered_connections)

    if all_connections:
        lines.append("### 隐藏联系")
        for conn in all_connections:
            ctype = conn.get("type", "reference")
            note = conn.get("note", conn.get("description", ""))
            source = conn.get("source", chain_id)
            target = conn.get("target", "")
            confidence = conn.get("confidence", "medium")
            evidence = conn.get("evidence", "")

            lines.append(f"- [{ctype}] {note}")
            lines.append(f"  源自: [entity_id:{source}] → [entity_id:{target}]")
            if evidence:
                lines.append(f"  证据: {evidence}")
            lines.append(f"  置信度: {confidence}")
            lines.append("")

    # Tensions (document-native + graph-discovered)
    all_tensions = list(doc.get("tensions", []))
    if discovered_tensions:
        all_tensions.extend(discovered_tensions)

    if all_tensions:
        lines.append("### 对弈张力")
        for t in all_tensions:
            lines.append(f"- [tension] {t.get('title', '')}")
            lines.append(f"  立场A: {t.get('side_a', '')}")
            lines.append(f"  立场B: {t.get('side_b', '')}")
            lines.append(f"  冲突维度: {t.get('conflict_dimension', '')}")
            if t.get("verifiable_by"):
                lines.append(f"  可验证方式: {t['verifiable_by']}")
            lines.append(f"  严重程度: {t.get('severity', 'medium')}")
            lines.append("")

    # Tool suggestions
    tool_suggestions = []
    for chunk in doc["chunks"]:
        tool_suggestions.extend(chunk.get("tool_suggestions", []))

    # Add comparison suggestions from connections
    comparison_targets = [
        c for c in all_connections if c.get("type") == "comparison"
    ]
    for ct in comparison_targets:
        tool_suggestions.append({
            "type": "对比查询",
            "name": f"可对比 [entity_id:{ct.get('target', '')}] — 调 connection-explorer",
        })

    if tool_suggestions:
        lines.append("### 可调用工具")
        for ts in tool_suggestions:
            ttype = ts.get("type", "")
            name = ts.get("name", "")
            if ttype == "对比查询":
                lines.append(f"- {name}")
            else:
                lines.append(f"- [{ttype}:{name}]")
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Knowledge Base Indexer
# ---------------------------------------------------------------------------

class KnowledgeBaseIndexer:
    """Manages the ChromaDB vector store and the networkx connection graph."""

    def __init__(self, kb_dir: str, vector_path: str, embedder: EmbeddingProvider):
        self.kb_dir = Path(kb_dir)
        self.embedder = embedder
        self.kb_dir.mkdir(parents=True, exist_ok=True)
        Path(vector_path).mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(path=vector_path)
        self.collection = self.client.get_or_create_collection("knowledge_chunks")
        self.graph = nx.MultiDiGraph()

        # Load existing graph if available
        graph_path = Path(kb_dir) / "connection_graph.json"
        if graph_path.exists():
            try:
                data = nx.readwrite.json_graph.node_link_graph(
                    json.loads(graph_path.read_text())
                )
                self.graph = data
                logger.info(f"Loaded graph: {self.graph.number_of_nodes()} nodes, "
                           f"{self.graph.number_of_edges()} edges")
            except Exception as e:
                logger.warning(f"Failed to load existing graph: {e}")

    def index_file(self, file_path: str) -> dict:
        """Index a single knowledge markdown file. Returns stats."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        content = path.read_text(encoding="utf-8")
        doc = parse_document(content)
        chain_id = doc["meta"].get("chain_id", path.stem)
        region = doc["meta"].get("region", "")
        topic = doc["meta"].get("topic", "")
        stats = {"chunks": 0, "edges": 0}

        # Index chunks into ChromaDB
        for idx, chunk in enumerate(doc["chunks"]):
            chunk_id = f"{chain_id}__{chunk['section']}__{idx}"
            text = f"[{region}][{topic}][{chunk['section']}] {chunk['title']}: {chunk['content']}"
            embedding = self.embedder.embed([text])[0]

            self.collection.upsert(
                ids=[chunk_id],
                embeddings=[embedding],
                metadatas=[{
                    "chain_id": chain_id,
                    "region": region,
                    "topic": topic,
                    "section": chunk["section"],
                    "title": chunk["title"],
                    "entities": ",".join(chunk["entities"]),
                }],
                documents=[text],
            )
            stats["chunks"] += 1

        # Add to graph
        self.graph.add_node(chain_id, region=region, topic=topic)
        for conn in doc.get("connections", []):
            target = conn.get("target", "")
            if not target:
                continue
            if target not in self.graph:
                self.graph.add_node(target)
            self.graph.add_edge(
                chain_id, target,
                type=conn.get("type", "reference"),
                note=conn.get("note", ""),
                confidence=conn.get("confidence", "medium"),
            )
            stats["edges"] += 1

        # Persist graph
        graph_path = self.kb_dir / "connection_graph.json"
        data = nx.readwrite.json_graph.node_link_data(self.graph)
        graph_path.write_text(json.dumps(data, ensure_ascii=False, indent=2))

        return stats

    def query(self, query_text: str, region: str | None = None,
              topic: str | None = None, max_results: int = 3) -> list[dict]:
        """Semantic search + structured context assembly."""
        query_embedding = self.embedder.embed([query_text])[0]

        where_filter = {}
        if region:
            where_filter["region"] = region
        if topic:
            where_filter["topic"] = topic

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=max_results * 10,  # Over-fetch, group by chain_id
            where=where_filter if where_filter else None,
        )

        if not results["ids"] or not results["ids"][0]:
            return []

        # Group by chain_id, pick best chains
        chain_scores: dict[str, float] = {}
        for i, chunk_id in enumerate(results["ids"][0]):
            meta = results["metadatas"][0][i]
            distance = results["distances"][0][i] if results.get("distances") else 1.0
            chain_id = meta["chain_id"]
            chain_scores[chain_id] = max(chain_scores.get(chain_id, 0.0), 1.0 - distance)

        top_chains = sorted(chain_scores.items(), key=lambda x: x[1], reverse=True)
        top_chains = top_chains[:max_results]

        outputs = []
        for chain_id, score in top_chains:
            doc = self._reconstruct_document(chain_id)
            if not doc:
                continue
            discovered_conns = self._discover(chain_id, depth=1)
            discovered_tensions = [
                {
                    "title": c.get("note", f"与 {c.get('target', '')} 存在矛盾"),
                    "side_a": chain_id,
                    "side_b": c.get("target", ""),
                    "conflict_dimension": "结论冲突",
                    "severity": c.get("confidence", "medium"),
                }
                for c in discovered_conns if c.get("type") == "contradiction"
            ]
            context = build_structured_context(doc, score, discovered_conns, discovered_tensions)
            outputs.append({"chain_id": chain_id, "score": score, "context": context})

        return outputs

    def discover_connections(self, entity_id: str, depth: int = 1,
                             types: list[str] | None = None) -> list[dict]:
        """BFS traversal on the connection graph."""
        return self._discover(entity_id, depth, types)

    def _discover(self, node: str, depth: int = 1,
                  types: list[str] | None = None) -> list[dict]:
        if node not in self.graph:
            return []
        result, visited, queue = [], {node}, [(node, 0)]
        while queue:
            current, d = queue.pop(0)
            if d >= depth:
                continue
            for neighbor in self.graph.neighbors(current):
                if neighbor in visited:
                    continue
                visited.add(neighbor)
                queue.append((neighbor, d + 1))
                for _, data in self.graph[current][neighbor].items():
                    if types and data.get("type") not in types:
                        continue
                    result.append({
                        "source": current, "target": neighbor,
                        "type": data.get("type", "reference"),
                        "note": data.get("note", ""),
                        "confidence": data.get("confidence", "medium"),
                        "depth": d + 1,
                    })
        return result

    def _reconstruct_document(self, chain_id: str) -> dict | None:
        """Rebuild a parsed document from ChromaDB chunks."""
        results = self.collection.get(where={"chain_id": chain_id})
        if not results["ids"]:
            return None

        chunks = []
        meta_pool = {}
        for i, cid in enumerate(results["ids"]):
            m = results["metadatas"][i]
            text = results["documents"][i] if results.get("documents") else ""
            chunks.append({
                "section": m.get("section", ""),
                "title": m.get("title", ""),
                "content": self._extract_body(text),
                "entities": ENTITY_RE.findall(text),
                "tool_suggestions": [
                    {"type": g[0], "name": g[1]}
                    for g in TOOL_SUGGESTION_RE.findall(text)
                ],
            })
            meta_pool = {
                "region": m.get("region", ""),
                "topic": m.get("topic", ""),
                "chain_id": chain_id,
            }

        section_order = {"数据层": 0, "分析层": 1, "结论层": 2}
        chunks.sort(key=lambda c: section_order.get(c["section"], 99))

        return {"meta": meta_pool, "chunks": chunks, "connections": [], "tensions": []}

    def _extract_body(self, doc_text: str) -> str:
        match = re.match(r"^\[[^\]]+\]\[[^\]]+\]\[[^\]]+\]\s*[^:]+:\s*(.+)", doc_text, re.DOTALL)
        return match.group(1) if match else doc_text

    def get_stats(self) -> dict:
        return {
            "total_chunks": self.collection.count(),
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
        }


# ---------------------------------------------------------------------------
# MCP Server
# ---------------------------------------------------------------------------

def create_server() -> Server:
    server = Server("structured-rag")

    kb_dir = os.environ.get("SRAG_KB_DIR", str(Path(KNOWLEDGE_BASE_DIR).resolve()))
    vector_path = os.environ.get("SRAG_VECTOR_PATH", str(Path(VECTOR_DB_PATH).resolve()))
    embedder = EmbeddingProvider()
    indexer = KnowledgeBaseIndexer(kb_dir, vector_path, embedder)

    @server.list_tools()
    async def list_tools() -> list[Tool]:
        return [
            Tool(
                name="query_knowledge_base",
                description=(
                    "从结构化知识库中检索信息。返回完整的逻辑链（数据→分析→结论），"
                    "附带隐藏联系（causal/comparison/contradiction/reference）和对弈张力。"
                    "输出格式遵循 CONTEXT_FORMAT_SPEC，支持下游 tool 链式调用。"
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "用户的自然语言查询"},
                        "region": {"type": "string", "description": "限定区域/领域（可选）"},
                        "topic": {"type": "string", "description": "限定主题（可选）"},
                        "include_connections": {
                            "type": "boolean", "description": "是否返回隐藏联系", "default": True,
                        },
                        "include_tensions": {
                            "type": "boolean", "description": "是否返回对弈张力", "default": True,
                        },
                        "max_results": {
                            "type": "integer", "description": "最多返回几个逻辑链", "default": 3,
                        },
                    },
                    "required": ["query"],
                },
            ),
            Tool(
                name="index_document",
                description=(
                    "将一个结构化 markdown 文件索引到知识库。文件必须遵守三段式格式"
                    "（[数据层]/[分析层]/[结论层]），包含 frontmatter 中的 region、topic、"
                    "chain_id、connections、tensions 字段。"
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "要索引的 markdown 文件路径"},
                        "force": {"type": "boolean", "description": "覆盖已有索引", "default": False},
                    },
                    "required": ["file_path"],
                },
            ),
            Tool(
                name="discover_connections",
                description=(
                    "在图结构中探索实体之间的关联。从指定 entity_id 出发，BFS 遍历连接图，"
                    "发现因果链、对比关系、矛盾关系、引用关系。"
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "entity_id": {"type": "string", "description": "实体标识"},
                        "depth": {"type": "integer", "description": "探索深度", "default": 1},
                        "types": {
                            "type": "array", "items": {"type": "string"},
                            "description": "关注的联系类型：causal, comparison, contradiction, reference",
                        },
                    },
                    "required": ["entity_id"],
                },
            ),
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
        if name == "query_knowledge_base":
            results = indexer.query(
                query_text=arguments["query"],
                region=arguments.get("region"),
                topic=arguments.get("topic"),
                max_results=arguments.get("max_results", 3),
            )
            if not results:
                return [TextContent(type="text",
                    text="未找到相关知识库条目。请确认查询范围，或先用 kb-builder 索引更多文档。")]
            parts = [f"## 查询: {arguments['query']}", f"命中 {len(results)} 个逻辑链\n"]
            for r in results:
                parts.append(r["context"] + "\n---\n")
            return [TextContent(type="text", text="\n".join(parts))]

        elif name == "index_document":
            file_path = arguments["file_path"]
            try:
                stats = indexer.index_file(file_path)
                totals = indexer.get_stats()
                return [TextContent(type="text", text=(
                    f"索引完成。\n"
                    f"- 本文件 chunk: {stats['chunks']}\n"
                    f"- 本文件新增边: {stats['edges']}\n"
                    f"- 知识库总计: {totals['total_chunks']} chunks, "
                    f"{totals['total_nodes']} 节点, {totals['total_edges']} 边"
                ))]
            except FileNotFoundError:
                return [TextContent(type="text", text=f"文件不存在: {file_path}")]

        elif name == "discover_connections":
            entity_id = arguments["entity_id"]
            depth = arguments.get("depth", 1)
            types = arguments.get("types")
            connections = indexer.discover_connections(entity_id, depth, types=types)
            if not connections:
                return [TextContent(type="text",
                    text=f"实体 '{entity_id}' 在连接图中没有找到关联。")]
            type_groups: dict[str, list] = {}
            for c in connections:
                type_groups.setdefault(c["type"], []).append(c)
            lines = [f"## 关联探索: {entity_id}", f"深度: {depth}\n"]
            icons = {"causal": "→", "comparison": "↔", "contradiction": "⚡", "reference": "→"}
            for ct, conns in type_groups.items():
                lines.append(f"### {icons.get(ct, '→')} [{ct}] ({len(conns)} 条)")
                for c in conns:
                    lines.append(
                        f"- `{c['source']}` → `{c['target']}`: "
                        f"{c.get('note', '')} "
                        f"(置信度: {c.get('confidence', 'medium')})"
                    )
                lines.append("")
            return [TextContent(type="text", text="\n".join(lines))]

        else:
            return [TextContent(type="text", text=f"未知工具: {name}")]

    return server


async def main():
    server = create_server()
    async with stdio_server() as (reader, writer):
        await server.run(
            reader, writer,
            InitializationCapabilities(sampling=None, experimental=None, roots=None),
            notification_options=NotificationOptions(
                tools_changed=False, resources_changed=False, prompts_changed=False,
            ),
        )


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
