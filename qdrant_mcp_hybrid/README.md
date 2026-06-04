# Qdrant MCP Stack

> Hybrid Search 長期記憶後端，為多 AI Agent 提供統一的語義向量儲存與 MCP 協定接口。

## 架構概覽

```
┌──────────────────────────────────────────────────────────────────┐
│                        Multi-Agent Layer                         │
│                                                                  │
│   ┌───────────────┐  ┌───────────────┐  ┌───────────────────┐   │
│   │  Claude / MCP │  │  Gemini / MCP │  │  任意 MCP Client  │   │
│   └───────┬───────┘  └───────┬───────┘  └────────┬──────────┘   │
└───────────┼──────────────────┼───────────────────┼──────────────┘
            │  MCP over HTTP (Streamable HTTP / SSE)│
            └──────────────────┬────────────────────┘
                               │ :8800
┌──────────────────────────────▼──────────────────────────────────┐
│                       mcp-qdrant (MCP Server)                    │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Tool: qdrant-store  │  Tool: qdrant-find               │    │
│  │  Tool: qdrant-list-collections                          │    │
│  └─────────────┬───────────────────────┬────────────────────┘   │
│                │  Dense Embed           │  Sparse Embed          │
│  ┌─────────────▼────────┐   ┌──────────▼───────────────────┐   │
│  │  Gemini Embedding 2  │   │  fastembed BM25              │   │
│  │  (3072-dim)          │   │  (動態稀疏向量)               │   │
│  └─────────────┬────────┘   └──────────┬────────────────────┘  │
└────────────────┼──────────────────────┼────────────────────────┘
                 │  RRF Fusion           │
                 └──────────┬────────────┘
                            │ :6333
┌───────────────────────────▼─────────────────────────────────────┐
│                   Qdrant Vector Database                         │
│               (Dense + Sparse Hybrid Collection)                 │
└─────────────────────────────────────────────────────────────────┘
```

每個 Agent 透過 MCP 協定呼叫相同的工具集（`qdrant-store` / `qdrant-find`），可用 `metadata.agent` 欄位在同一 Collection 內隔離各 Agent 的記憶，亦可跨 Agent 共享知識。

---

## 核心元件

| 元件 | 角色 | 預設埠號 | 說明 |
| :--- | :--- | :--- | :--- |
| **Qdrant** | Vector Database | `6333` | 儲存 Dense + Sparse 雙向量與 payload |
| **mcp-qdrant** | MCP Protocol Bridge | `8800` | 將 Qdrant 封裝為 MCP 工具，供所有 Agent 調用 |

---

## Hybrid Search 設計

使用 **Dense + Sparse 雙向量**，以 **RRF (Reciprocal Rank Fusion)** 合併排序：

| 向量類型 | 預設模型 | 維度 | 用途 |
| :--- | :--- | :--- | :--- |
| **Dense** | fastembed (`BAAI/bge-small-en-v1.5`) | 384 | 語意理解（本機推論，無需 API key） |
| **Sparse** | fastembed BM25 (`Qdrant/bm25`) | 動態 | 關鍵字精確匹配 |

> **進階：** 設定 `EMBEDDING_PROVIDER=gemini` + `GEMINI_API_KEY` 可切換至 Gemini Embedding 2（3072 維），語意品質更佳但需要 Google AI API key。

---

## 目錄結構

```
qdrant_mcp_hybrid/
├── docker-compose.yml        # Service orchestration
├── Dockerfile                # Build mcp-qdrant from source + patches
├── .env.example              # Environment variable template (複製為 .env 後填值)
├── patches/
│   ├── gemini.py             # GeminiEmbeddingProvider 實作
│   ├── types_patch.py        # EmbeddingProviderType enum (新增 GEMINI)
│   ├── factory_patch.py      # Embedding factory with Gemini branch
│   ├── qdrant_patch.py       # QdrantConnector with Hybrid Search + RRF
│   └── mcp_server_patch.py   # MCP server with metadata filter support
├── scripts/
│   └── backup_memories.py    # 匯出 Collection 至 JSONL (無向量)
└── README.md
```

---

## 環境變數

複製 `.env.example` 並填入對應值：

```bash
cp .env.example .env
```

| 環境變數 | 預設值 | 說明 |
| :--- | :--- | :--- |
| `EMBEDDING_PROVIDER` | `fastembed` | Dense Embedding 供應商（`fastembed` 或 `gemini`） |
| `COLLECTION_NAME` | `knowledge_base` | Qdrant collection 名稱 |
| `EMBEDDING_MODEL` | `models/gemini-embedding-2-preview` | 僅 `gemini` 模式使用 |
| `GEMINI_API_KEY` | — | 僅 `gemini` 模式需要，從 [aistudio.google.com](https://aistudio.google.com) 取得 |
| `SPARSE_EMBEDDING_MODEL` | `Qdrant/bm25` | Sparse 向量模型 |
| `FASTEMBED_CACHE_PATH` | `/app/models_cache` | fastembed 模型快取路徑（容器內） |

> 預設使用 fastembed，**不需要任何 API key** 即可啟動。若要切換至 Gemini，在 `.env` 中設定 `EMBEDDING_PROVIDER=gemini` 和 `GEMINI_API_KEY`。

---

## 快速啟動

### 1. 前置需求

- Docker & Docker Compose v2
- （可選）`GEMINI_API_KEY` — 僅在 `EMBEDDING_PROVIDER=gemini` 時需要

### 2. 啟動服務

```bash
# 第一次啟動（含 image 建置）
docker compose up -d --build

# 驗證服務狀態
docker compose ps
curl http://localhost:6333/healthz          # Qdrant
curl http://localhost:8800/mcp/             # MCP Server (列出可用工具)
```

### 3. 設定 MCP Client

在 Claude Desktop / 任意 MCP Client 的設定檔中加入：

```json
{
  "mcpServers": {
    "qdrant-memory": {
      "type": "streamableHttp",
      "url": "http://localhost:8800/mcp/",
      "toolNamePrefix": "qdrant"
    }
  }
}
```

多個 Agent 可同時指向相同端點，透過 `metadata.agent` 欄位識別記憶歸屬。

---

## Multi-Agent 記憶架構

同一 Qdrant Collection 可服務多個 Agent、多個使用者。透過 `metadata` 欄位實現隔離或共享，不需要為每個 Agent 建立獨立的 Collection。

### Metadata 欄位設計

建議在每次 `qdrant-store` 呼叫時帶入以下欄位：

| 欄位 | 用途 | 範例值 |
| :--- | :--- | :--- |
| `agent` | Agent 識別碼 | `"claude"`, `"gemini"`, `"cursor"` |
| `user` | 使用者識別碼 | `"alice"`, `"bob"` |
| `group` | 群組 / 團隊 | `"engineering"`, `"research"` |
| `source` | 記憶來源 | `"conversation"`, `"document"`, `"manual"` |
| `scope` | 可見範圍 | `"private"`, `"team"`, `"global"` |

### 使用情境

#### 1. 單一 Agent — 個人記憶

最簡單的用法，一個 Agent 搭配一個使用者：

```json
// qdrant-store
{
  "information": "使用者偏好深色模式，程式碼風格偏好 functional",
  "metadata": {
    "agent": "claude",
    "user": "alice",
    "source": "conversation"
  }
}
```

```json
// qdrant-find — 僅查詢自己的記憶
{
  "query": "使用者的偏好設定",
  "filter": { "user": "alice" }
}
```

#### 2. Multi-Agent — 共享使用者知識

多個 Agent 服務同一位使用者，共享記憶但可按 Agent 篩選：

```json
// Claude 寫入
{
  "information": "專案 X 的 API 設計已確定用 REST + OpenAPI",
  "metadata": {
    "agent": "claude",
    "user": "alice",
    "source": "conversation",
    "scope": "private"
  }
}
```

```json
// Gemini 查詢 — 讀取所有 Agent 幫 alice 存的記憶
{
  "query": "專案 X 的技術決策",
  "filter": { "user": "alice" }
}
```

```json
// 或僅讀取 Claude 的記憶
{
  "query": "專案 X 的技術決策",
  "filter": { "user": "alice", "agent": "claude" }
}
```

#### 3. 群組共享 — 團隊知識庫

團隊成員的 Agent 可存取共享知識，同時保有個人記憶：

```json
// 存入團隊共享知識
{
  "information": "production DB 連線要用 read replica，不可直連 primary",
  "metadata": {
    "agent": "claude",
    "user": "alice",
    "group": "engineering",
    "scope": "team"
  }
}
```

```json
// Bob 的 Agent 查詢團隊知識
{
  "query": "DB 連線注意事項",
  "filter": { "group": "engineering", "scope": "team" }
}
```

#### 4. 全域知識 — 所有人可見

```json
{
  "information": "公司統一使用 UTC 時間戳，前端轉換為本地時區",
  "metadata": {
    "agent": "claude",
    "scope": "global",
    "source": "manual"
  }
}
```

### System Prompt 整合

在 MCP Client 的 system prompt 中加入以下指示，讓 Agent 自動帶入正確的 metadata：

```markdown
## 記憶管理

你可以透過 MCP 工具 `qdrant-store` 和 `qdrant-find` 管理長期記憶。

### 寫入記憶

每次呼叫 `qdrant-store` 時，**必須**在 metadata 中帶入：

- `agent`: 你的身份識別碼（使用 "claude"）
- `user`: 當前使用者（使用 "{{USER_ID}}"）
- `source`: 記憶來源（conversation / document / manual）
- `scope`: 可見範圍
  - `private`: 僅此使用者可見
  - `team`: 同群組可見
  - `global`: 所有人可見

範例：
```json
{
  "information": "使用者偏好 TypeScript strict mode",
  "metadata": {
    "agent": "claude",
    "user": "{{USER_ID}}",
    "source": "conversation",
    "scope": "private"
  }
}
```

### 查詢記憶

使用 `qdrant-find` 時，視情境選擇 filter：

- 查詢個人記憶：`{"filter": {"user": "{{USER_ID}}"}}`
- 查詢團隊知識：`{"filter": {"group": "engineering", "scope": "team"}}`
- 不帶 filter：搜尋全部記憶（含 global scope）

### 何時主動記憶

遇到以下情境時，主動呼叫 `qdrant-store`：
1. 使用者明確說「記住」「記下來」
2. 確認了重要技術決策或架構方向
3. 發現使用者的偏好或習慣
4. Debug 完成後的 root cause 與解法
```

> **提示：** 將 `{{USER_ID}}` 替換為實際的使用者識別碼。若僅單人使用，可省略 `user` 和 `group` 欄位。

---

## 進階模式：記憶計劃與 Context 壓縮

當對話 context 接近上限時，可透過「記憶計劃」模式實現跨 session 的連續工作：

### 概念

```
Session N (context 接近滿)
  ├── 1. 摘要當前進度與決策
  ├── 2. 規劃「下次 session 需要的記憶焦點」
  └── 3. 存入 Qdrant（摘要 + 記憶計劃）

Session N+1 (啟動)
  ├── 1. 載入記憶計劃
  ├── 2. 按計劃批次提取相關記憶
  └── 3. 從中斷處繼續工作
```

### 步驟 1：Context 壓縮 — 摘要 + 記憶計劃

當 Agent 偵測到 context 即將耗盡（或使用者主動觸發），執行以下流程：

```json
// 1. 存入對話摘要
{
  "information": "## Session 摘要 (2026-05-10)\n\n- 完成 API 路由重構 (users, orders)\n- 決定統一用 Zod schema 做輸入驗證\n- orders 模組的 unit test 尚未完成\n- 待處理：payment webhook 整合",
  "metadata": {
    "agent": "claude",
    "user": "alice",
    "source": "conversation_summary",
    "scope": "private",
    "tags": ["api", "refactoring", "session-summary"]
  }
}
```

```json
// 2. 存入記憶計劃（下次 session 的提取指引）
{
  "information": "## 記憶計劃\n\n下次 session 啟動時，請依序查詢以下記憶：\n1. 「API 路由重構進度」— 確認已完成和未完成的模組\n2. 「Zod schema 驗證規範」— 載入已確定的 schema 設計\n3. 「payment webhook」— 提取相關的第三方 API 規格\n4. 「orders unit test」— 確認測試覆蓋現況",
  "metadata": {
    "agent": "claude",
    "user": "alice",
    "source": "memory_plan",
    "scope": "private",
    "importance": "high",
    "tags": ["memory-plan", "session-bootstrap"]
  }
}
```

### 步驟 2：Session 啟動 — 載入記憶計劃

下次 session 開始時，Agent 先查詢最近的記憶計劃：

```json
// 查詢最新的記憶計劃
{
  "query": "記憶計劃 session 啟動",
  "filter": { "source": "memory_plan", "user": "alice" }
}
```

取得計劃後，依序執行計劃中列出的查詢，批次載入所需 context：

```json
// 按計劃逐項提取
{"query": "API 路由重構進度", "filter": {"user": "alice"}}
{"query": "Zod schema 驗證規範", "filter": {"user": "alice"}}
{"query": "payment webhook 第三方 API", "filter": {"user": "alice"}}
{"query": "orders unit test 覆蓋", "filter": {"user": "alice"}}
```

### System Prompt 整合（記憶計劃版）

在 system prompt 中加入以下段落，啟用記憶計劃行為：

```markdown
## Context 管理

### Session 啟動
每次對話開始時，先查詢是否有未完成的記憶計劃：
- 呼叫 `qdrant-find`，query 為「記憶計劃 session 啟動」，filter 為 `{"source": "memory_plan"}`
- 若找到計劃，依序執行計劃中的查詢，載入必要 context
- 載入後簡要告知使用者：「已載入上次的工作進度，準備繼續。」

### Context 壓縮
當你感覺對話即將達到 context 上限，主動執行：
1. 摘要目前的進度、決策、待辦事項 → `qdrant-store`（source: conversation_summary）
2. 列出下次 session 需要查詢的記憶焦點 → `qdrant-store`（source: memory_plan）
3. 告知使用者：「已儲存進度摘要和記憶計劃，下次對話會自動載入。」
```

---

## Patch 機制說明

MCP Server 從[官方原始碼](https://github.com/qdrant/mcp-server-qdrant)建置，於 `Dockerfile` 中注入以下覆蓋檔案：

| Patch 檔 | 目標路徑 | 覆蓋功能 |
| :--- | :--- | :--- |
| `gemini.py` | `embeddings/gemini.py` | Gemini Dense Embedding Provider |
| `types_patch.py` | `embeddings/types.py` | 新增 `GEMINI` Enum 值 |
| `factory_patch.py` | `embeddings/factory.py` | Factory 路由至 Gemini branch |
| `qdrant_patch.py` | `qdrant.py` | Hybrid Search + RRF 查詢邏輯 |
| `mcp_server_patch.py` | `mcp_server.py` | metadata filter 透傳支援 |

---

## 更新

```bash
# 拉取 Qdrant 最新官方 image
docker compose pull qdrant

# 重建 mcp-qdrant（含 base image 更新）
docker compose build mcp-qdrant --pull

# 重啟所有服務
docker compose up -d --force-recreate

# 清理舊 image（可選）
docker image prune -f
```

---

## 備份

```bash
pip3 install qdrant-client
python3 scripts/backup_memories.py \
  --host localhost \
  --port 6333 \
  --collection <your_collection> \
  --output backup_$(date +%Y%m%d).jsonl
```

輸出為無向量的 JSONL 檔案（id + payload），可用於災難復原或 Collection 遷移。

---

## 安全注意事項

- **`.env` 不可 commit**：請確認 `.gitignore` 包含 `.env` 和 `*.jsonl`。
- **JSONL 備份為敏感資料**：備份匯出的 JSONL 含有完整記憶內容，存放於本機即可，不應上傳至任何公開儲存庫。
- **Qdrant REST API 預設無認證**：`6333` 埠僅應綁定至內網或 localhost，不可直接暴露於公網。生產環境請設定 `QDRANT__SERVICE__API_KEY`。
- **MCP Server 無內建認證**：`8800` 埠同理，應透過反向代理或防火牆控制存取。
- **容器預設以 root 執行**：如部署至多人共用環境，建議在 Dockerfile 加入非特權使用者。