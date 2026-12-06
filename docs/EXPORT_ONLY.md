# 只导出微信/QQ聊天记录（轻量模式）

适合：**只需要把微信/QQ聊天记录导出成 Markdown/JSONL，用于备份、迁移、自己查看，或者交给别的工具。**

不需要：

- 搜索内核 `engine/`
- SQLite 向量索引
- BGE / reranker 模型
- Hub / Web UI
- GPU

只需要：

- Windows（微信/QQ 客户端在本机）
- Python 3.10+
- 本目录的 `export_history.py` + `adapters/` + `tools/`
- 对应数据源的本机数据库/客户端

## 1. 安装最小依赖

```powershell
cd chatbridge
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-export.txt
```

CMD 用户把最后一行换成 `.venv\Scripts\activate.bat`。

Windows 上解密 QQ NT 数据库还需要：

```bash
pip install sqlcipher3-binary
```

QQ 私聊还需要 `qqcli`（本仓库不附带二进制）：

```
D:\aimem-tools\qqcli\qq.exe
```

可用环境变量 `CHATBRIDGE_QQCLI_DIR` 指向其他目录。

## 2. 一条命令导出

```bash
# 微信
python export_history.py --source wechat --out D:\chat-history

# QQ
python export_history.py --source qq --out D:\chat-history

# 两个都导
python export_history.py --source all --out D:\chat-history
```

先看配置是否 OK（不写文件）：

```bash
python export_history.py --source wechat --out D:\chat-history --dry-run
python export_history.py --source qq --out D:\chat-history --dry-run
```

## 3. 输出结构

```
D:\chat-history\
  .manifest.wechat.json
  .manifest.qq.json
  manifest.json
  wechat\<account>\private\*.md
  wechat\<account>\group\*.md
  qq\<account>\private\*.md
  qq\<account>\group\*.md
```

每个会话一个 Markdown，带发送者、时间、消息 ID；图片在 `media/`（有 key 时解码，没有则占位）。

> 轻量模式不生成“一个巨大的合并 Markdown”；它保留会话边界，方便后续检索或迁移。

## 4. 常见问题

### 微信提示找不到数据目录

确认微信 4.x 已登录，且 `%USERPROFILE%\Documents\xwechat_files\wxid_*` 存在。

### 微信图片取不到 key

图片会保留占位，不影响文字历史。需要微信在运行且有对应版本工具支持。

### QQ 返回 `incomplete`

这是保护：本次导出明显少于历史，适配器不会覆盖旧 spool。检查 `NTQQ_DB_KEY`、`qqmd/out` 快照或 `qqcli`。

不要为了绕过保护随便加 `--full`；`--full` 会允许覆盖。

### 只想导出私聊 / 群聊

当前适配器按会话全量导出；群聊/昵称需要 QQ 解码器（`tools/qq/`）或旧快照。

## 5. 之后想搜索/接 Agent

轻量导出产物就是完整功能的 spool。按根 README 的“完整功能”启动：

```bash
aimem serve --db a.db --store a.vectors --watch D:\chat-history
```

然后 Agent 可以查询：

```
GET /api/search?q=我上次说想买的相机&source=wechat&limit=5
GET /api/search?q=最近反复提到的球队&source=qq&limit=5
```

## 6. 边界

- 只读本机数据，不上传。
- 不包含实时收发/自动回复。
- 不做群控/营销。
- 聊天记录含第三方个人信息，请自行确认合规与授权。
