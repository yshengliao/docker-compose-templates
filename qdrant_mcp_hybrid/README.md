# Qdrant + MCP Hybrid Search（AI / Retrieval）

本機多語系知識檢索範例，適用支援 MCP Streamable HTTP 的工具及 Agent。Qdrant 儲存 Dense／Sparse vectors 和原始 Payload，MCP 封裝文件儲存與檢索。預設使用本機 Embedding，第一次需下載公開模型。這不是多租戶記憶隔離服務。

```text
MCP Client → 127.0.0.1:8800/mcp → MCP server
                        ├─ local multilingual FastEmbed
                        ├─ FastEmbed BM25 sparse vectors
                        └─ Qdrant → RRF → retrieval
```

## 啟動

```sh
./scripts/init-env.sh qdrant_mcp_hybrid
cd qdrant_mcp_hybrid
docker compose up -d --build
docker compose ps
curl -fsS http://127.0.0.1:6333/collections
```

MCP 設定採用 `http://127.0.0.1:8800/mcp`（Streamable HTTP）。Qdrant REST 查詢使用 `http://127.0.0.1:6333`。兩者皆預設僅主機 loopback；沒有應用層驗證，請勿公開。若 MCP 用在容器內，改用 project 的 service hostname。

| 變數 | 預設或用途 |
|---|---|
| `EMBEDDING_PROVIDER` | `fastembed`（本機） |
| `EMBEDDING_MODEL` | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`，384 維 |
| `SPARSE_EMBEDDING_MODEL` | `Qdrant/bm25` |
| `COLLECTION_NAME` | `knowledge_base`（預設單 collection） |
| `QDRANT_IMAGE` | `qdrant/qdrant:v1.20.4` |
| `QDRANT_PORT` / `MCP_PORT` | `6333` / `8800` |
| `QDRANT_READ_ONLY` | `false`；設 true 後不註冊 store 工具，不代表完整存取控制 |
| `GEMINI_API_KEY` | 僅選擇 Gemini 時需要，保存在未追蹤的 `.env` |

模型切換必須使用新的 collection 或重建索引。模型名稱、向量維度、語意空間不能混用。BM25 分別用 `passage_embed` 和 `query_embed` 處理文件與查詢。預設 FastEmbed BM25 的中文斷詞品質未做語料級評測；正式中文檢索應另驗證 unigram/bigram 或支援中文的詞彙索引。RRF 不是所有問題都一定優於 Dense。

遠端 Gemini 僅為選配：自行設定 `EMBEDDING_PROVIDER=gemini`、符合既有 3072 維 provider 的 `EMBEDDING_MODEL` 及 API key。這會將嵌入內容傳送給 Gemini；請確認資料可對外傳送。此路徑不在無憑證本機驗收範圍。

## 可重現的通用範例

在 MCP Client 呼叫 `qdrant-store`，例如：

```json
{"information":"合成測試：青色蘋果 sample-alpha","metadata":{"source":"alpha","category":"demo"}}
```

再呼叫 `qdrant-find`：

```json
{"query":"青色蘋果","filter":{"source":"alpha"}}
```

Metadata filter 是查詢條件，不是存取控制；不能用來保證不同使用者的資料隔離。資料仍為可讀的 Payload，勿將秘密或憑證當作記憶儲存。

## 版本與資料

Dockerfile 固定 Python 基底 image 的 digest 和 [MCP 0.9.0 的 commit](https://github.com/qdrant/mcp-server-qdrant/tree/f161fe03b3f577dfae09d999039d57f76e6ff216)，再套用本機修改。衍生模組適用 [Apache-2.0](patches/LICENSE)。[requirements.txt](requirements.txt) 固定執行期套件版本，建置時會執行 `pip check`。模型權重、系統套件及建置工具仍可能變動。

使用 named volume 保存 Qdrant 資料及模型快取；舊版本的 bind mount `data/qdrant_storage` 不會自動遷移。先核對模型與向量 schema、備份，再依 Qdrant 官方遷移流程處理。`backup_memories.py` 只匯出 payload JSONL，不是完整的 snapshot（沒有向量）。

停止用 `docker compose down`；只有可捨棄的環境才執行 `docker compose down -v`。模板不是生產環境安全配置。
