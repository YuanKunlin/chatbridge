# ChatBridge · 微信/QQ 聊天记录导出、搜索与 Agent 记忆

> 支持微信/QQ聊天记录导出、备份为 Markdown，也支持把它们变成 Agent 可检索的用户记忆；文件、邮箱同样是可选数据源。

## 两种用法

| 你只需要 | 入口 | 需要准备 |
|---|---|---|
| **导出/备份微信、QQ聊天记录** | `chatbridge/export_history.py`，详见 [docs/EXPORT_ONLY.md](docs/EXPORT_ONLY.md) | Windows、本机微信/QQ数据、Python；**不需要搜索内核/模型** |
| **导出 + 搜索 + Agent 总结** | 本文下半部分的完整流程 | 搜索内核、可选 BGE/精排模型、可选 Hub |

### 只导出聊天记录（轻量模式）

```powershell
cd chatbridge
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-export.txt

python export_history.py --source all --out D:\chat-history
```

- 微信：本地库/图片 → Markdown
- QQ：qqcli 私聊 + 解码器群聊/昵称 → Markdown
- 输出是 spool，每个会话一个 Markdown；不启动搜索服务，不加载模型
- Windows QQ 解密需 `pip install sqlcipher3-binary`；QQ 私聊需本机 `qqcli`
- 完整说明：[docs/EXPORT_ONLY.md](docs/EXPORT_ONLY.md)

## 完整功能：把历史变成 Agent 记忆

ChatBridge 把本地 **微信 / QQ 聊天历史**（以及文件、邮箱）转换为 Agent 可检索的统一记忆。

它让 Agent 不只看当前会话，还能从长期聊天记录中：

- **了解/总结用户习惯**：作息、消费、学习/工作节奏、反复出现的安排与偏好
- **查找对应历史**：某件事什么时候发生、和谁提过、前后怎么决定
- **发现爱好与兴趣**：游戏、球队、技术栈、音乐、旅行、常去的店
- **还原时间线**：把散落在不同群/私聊里的同一主题串起来
- **补充文件与邮件上下文**：聊天里提到的文档、账单、项目资料

> 聊天记录来自本机导入/解码，**只读、默认不上传**；这不是实时监听或自动回复工具。

## 为什么这是 Agent 的能力扩展

普通 Agent 的记忆通常只有：

```
当前会话 + 少量手动保存的偏好
```

ChatBridge 补上的是：

```
微信/QQ 长期历史
  → 统一消息格式（谁是发送者、什么时间、哪个群/私聊、图片 OCR）
  → 文件/邮箱
  → 本地混合检索（FTS5 + 向量 + RRF + 可选精排）
  → Agent 按需查询、验证、总结
```

因此 Agent 可以回答/处理：

| 场景 | Agent 可以做什么 |
|---|---|
| 用户习惯 | 从长期消息里找“几点活跃、常点什么外卖、最近在忙什么” |
| 偏好与决策 | 找“之前讨论过的方案、最后为什么选它” |
| 兴趣爱好 | 找反复出现的游戏/球队/器材/旅行目的地 |
| 人际关系与群聊 | 找“在哪个群、和谁、什么时候说过” |
| 历史事实 | 精确查某句话、某个链接、某张图片的上下文 |
| 文件/账单 | 把聊天提到的文件与本地文件、邮件串起来 |

> ChatBridge 返回的是**可验证的片段和路径**；总结由 Agent 在读取片段后完成，避免把检索结果直接当成事实。

## 完整功能的转化链路

```
微信本地库 / QQ NT 数据库
        ↓  只读导出
chatbridge/adapters/{wechat,qq}
        ↓  统一 chat-md/1
D:\aimem-spool\  （或任意 spool 目录）
        ↓  manifest + 增量导入
engine/aimem  （FTS5 + 向量 + RRF）
        ↓
Agent / Web UI 查询
```

### 微信

- 本地 SQLCipher 库、图片 `.dat`、WXGF/OCR
- 按账号/群/私聊归一化，保留发送者、时间、消息类型
- 图片文字可作为 caption 参与检索
- 缺图片 key 时保留占位，不阻塞文本历史

### QQ

- `qqcli` 读取私聊；现有解码器补群聊与昵称
- 统一消息 ID/时间/发送者，重复导出幂等
- 缺少 `NTQQ_DB_KEY` 时可用旧快照兜底
- 有“本次导出明显缩水”保护，避免坏刷新覆盖好历史

### 统一契约

- `chatbridge/core/CONTRACT.md`：spool + manifest + `chat-md/1`
- 增量导入；只有 `complete=true` 的完整导出才允许清理旧 scope
- 所有来源共用同一个搜索内核，Agent 不需要分别接微信/QQ

## Agent 怎么用

启动搜索服务后，Agent 只需要查统一 API：

```bash
# 查微信/QQ 历史
GET /api/search?q=我上次说想买的相机&source=wechat&limit=5
GET /api/search?q=最近反复提到的球队&source=qq&limit=5

# 查文件/邮件
GET /api/search?q=房租 发票&source=fs&limit=5
GET /api/search?q=GitHub 账单&source=email&limit=5
```

推荐 Agent 流程：

1. 用自然语言查历史/习惯/爱好
2. 拿回路径、时间、发送者、片段
3. 需要时读取上下文
4. 基于证据总结，而不是凭检索分数猜

## 目录

```
chatbridge/                 # 数据总线
  adapters/wechat/          # 微信本地库 -> chat-md
  adapters/qq/              # QQ(qqcli + 解码器) -> chat-md
  adapters/email/           # IMAP -> 线程 Markdown
  tools/wechat/             # 微信解密/图片/Markdown 解码脚本
  tools/qq/                 # QQ NT 解码器
  export_history.py         # 只导出聊天记录的轻量入口
  requirements.txt
  requirements-export.txt
  core/                     # CONTRACT / validator / manifest merge
  hub/                      # CLI + Web 8766
  spool-dev/sample/         # 三源合成样例
engine/                     # 搜索内核 aimem
  src/aimem/                # FTS5 + 向量 + RRF + rerank + server
  tests/
launcher/                   # Windows 本地启动器
```

## 完整功能快速开始

```bash
cd engine
python3 -m venv .venv && . .venv/bin/activate
pip install -e .
pip install -r ../chatbridge/requirements.txt

python -m aimem.cli --db a.db init
python -m aimem.cli --db a.db serve --port 8765
```

导入合成样例并校验契约：

```bash
cd chatbridge
python3 core/validate_spool.py spool-dev/sample --strict
python3 core/merge_manifest.py spool-dev/sample
```

Hub：

```bash
cd chatbridge
python -m hub web --spool spool-dev/sample --port 8766
```

## 隐私与边界

- 适配器只读本机数据；搜索全部本地。
- 仓库不包含真实账号、聊天库、图片或模型。
- 微信/QQ 解码涉及本地客户端，请自行确认合规与账号风险。
- 主要价值是“历史记忆与检索”；实时收发、自动回复不在当前实现内。

## 状态

这是从个人项目中整理出的研究与工程实现，包含已知限制：

- 微信图片 key 依赖 Windows 进程内存；缺失时图片为占位。
- QQ 群聊/昵称依赖现有解码器与快照；需要 `NTQQ_DB_KEY` 时才能补全。
- 搜索暂无“无证据/低置信”阈值。
- macOS 可移植性分析见 `docs/macos-port-analysis.md`。

测试：`./scripts/check.sh`。

## 开发与提交

源码以本仓库为准，变更后直接 `git push`；运行时同步见 [docs/WORKFLOW.md](docs/WORKFLOW.md)。

> English keywords: WeChat chat history export, QQ chat history export, backup, Markdown, local search, agent memory.
