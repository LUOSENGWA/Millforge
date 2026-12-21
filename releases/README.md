# releases/ — 模块分发镜像（alpha / beta / stable）

本目录是**模块产物的分发镜像**（`teamharness` / `agentteams-matrix` / `qwen-code-bridge` / `taskforge`）。

**stable 暂存（2026-11-08）**：`teamharness` 与 `agentteams-matrix` 均为 0.1.0，产物来自 AgentTeams **v1.2.6 tag `9301e533e`**（stable 已重建），条目在 `releases/stable/channels.json`。

**当前 beta（2026-11-09）：`teamharness` / `agentteams-matrix` 均为 `0.1.1-beta.1`** —— 来自上游 main `41ef2358a` + 版本 bump（release 分支 `9a25eb6a8`），包含上游 #1512 与 #1557；产物在 `releases/teamharness/0.1.1-beta.1/`、`releases/agentteams-matrix/0.1.1-beta.1/`，条目在 `releases/beta/channels.json`（`pluginId=agentteams-matrix-channel`，含 `requires`/`commit`/`published_at`/`deprecated`）。上一版 `0.1.0` 保留作回滚点；stable 仍为 `0.1.0`。

**stable 新增（2026-11-08）：`qwenpaw-qwencode-bridge` 0.3.0** —— 来自上游 `agentscope-ai/AgentTeams#1411` 合并提交 `c31dc45df`（`plugins/qwen-code-bridge`），**版本取上游清单 0.3.0，不做发布侧篡改**。产物 `qwenpaw-qwencode-bridge-0.3.0.zip`（34 文件，根 `qwen-code-bridge/`，已排除 tests/pycache/web-shell-dist），`pluginId=qwen-code-bridge`，模块文档见 `releases/qwenpaw-qwencode-bridge/README.md`。alpha/beta 通道已开同模块（`latest: null`），后续版本直接落位即可。

**当前 alpha（2026-12-21 重发）：`teamharness` 0.1.1-alpha.3**（`teamharness-qwenpaw-0.1.1-alpha.3.zip` / `teamharness-qwenpaw.zip` / `teamharness.tar.gz`；来自 main-based 0.1.1 栈 #1520→#1506→#1507，commit `37ae82937`；首次发布后的同版本重发，详见下方安装节）。`agentteams-matrix` 最近 alpha 仍为 `0.1.1-alpha.2`；`teamharness` 0.1.1-alpha.2 保留用于回滚。

它不是构建目录：产物由上游仓库（AgentTeams 的发布 workflow）构建，本目录只承载**可下载的副本 + 索引**。**不做自动同步**；索引由发布操作/人工提交，前端按 channel 检查更新。

> 为什么放仓库内容而不是只依赖 GitHub Releases：普通 git 镜像（包括没有 release 镜像能力的 GitCode）只同步仓库内容。放这里，GitHub raw 可直接下载；GitCode 镜像通过 `git clone`/`git fetch` 同步（实测 `raw.gitcode.com` 对部分产物路径会返回 403/404，直接下载请优先 GitHub raw，或 clone 后本地取包）。

## 布局

```
releases/
├── alpha/channels.json       # alpha 通道索引
├── beta/channels.json        # beta 通道索引
├── stable/channels.json      # stable 通道索引
├── <module>/
│   └── <version>/
│       ├── <module>-<version>.tar.gz
│       ├── <module>-<version>-qwenpaw.zip
│       ├── sha256sums.txt
│       └── release-manifest.json
```

- `<module>`：`teamharness` / `agentteams-matrix` / `qwenpaw-qwencode-bridge`（pluginId `qwen-code-bridge`） / `taskforge`。
- `<version>`：alpha = `<semver>-alpha.N`，beta = `<semver>-beta.N`，stable = `<semver>`。
- **channel 只决定索引文件；artifact 路径始终是 `releases/<module>/<version>/<artifact>`**。
- 旧版本目录保留，不删除；回滚靠重新安装旧版本。

## channels.json

每个 channel 一个独立索引；`channel` 字段必须与目录一致。

```json
{
  "schema": 1,
  "channel": "beta",
  "updated_at": "2026-11-03T00:00:00Z",
  "modules": {
    "teamharness": {
      "kind": "plugin",
      "latest": "0.1.0",
      "versions": {
        "0.1.0": {
          "artifacts": [
            {"name": "teamharness-qwenpaw-0.1.0.zip", "sha256": "…"},
            {"name": "teamharness.tar.gz", "sha256": "…"}
          ],
          "requires": {"agentteams": ">=1.2.6", "contracts": "1", "tool_schema": "1"},
          "commit": "…",
          "published_at": "2026-11-03T00:00:00Z",
          "deprecated": false
        }
      }
    }
  }
}
```

- `latest` = 该 channel 内最高版本；旧版本继续保留，安装时可显式指定。
- `kind`：`plugin` / `bundle` / `runner`；`plugin` = `teamharness` / `qwenpaw-qwencode-bridge`（pluginId `qwen-code-bridge`），`bundle` = `agentteams-matrix`，`runner` = `taskforge`（1.2.6 暂不发布）。
- `pluginId`：QwenPaw 内实际安装的 plugin id；缺省 = 模块名。MX 为 `agentteams-matrix-channel`。
- `deprecated: true`：标记停用但保留文件；客户端不应默认安装。
- 客户端（安装器 / 工作台）只认所选 channel 的这份契约；controller 取 `releases/<channel>/channels.json`。

## 渠道规则

| channel | tag | GitHub Release | 索引/产物 |
|---|---|---|---|
| alpha | `<module>-v<semver>-alpha.N` | 不建 Release | 直接提交 `releases/alpha/channels.json` + 产物 |
| beta | `<module>-v<semver>-beta.N` | 建 prerelease（可选，人工取件/记录） | 人工/CI 复制到 `releases/beta/channels.json` + 产物 |
| stable | `<module>-v<semver>` | 建正式 release（可选） | 人工/CI 复制到 `releases/stable/channels.json` + 产物 |

**不提供自动同步**：beta/stable 的 Release 不是客户端依赖，也不会自动写入本仓；必须显式提交索引和产物。alpha 不建 Release。

## 如何新增一个版本

1. 上游打对应 channel 的 tag，构建产物。
2. 把产物放到 `releases/<module>/<version>/`。
3. 更新对应 `releases/<channel>/channels.json` 的 `versions` 和 `latest`。
4. 校验 sha256，提交并双推 GitHub + GitCode。

**不要删除旧版本**；stable 回滚依赖旧目录和旧 `versions` 条目。

## 校验

- `sha256sums.txt` 使用**包相对文件名**：`cd releases/<module>/<version> && sha256sum -c sha256sums.txt`。
- 同版本号在 beta 与 stable 两个源都出现时，sha256 必须一致；不一致时客户端应拒绝安装。

## 脚本

`tools/sync_beta.py` 是 **beta-only 的旧助手**（只处理 `-beta.N`，写 `releases/beta/channels.json`），不属于运行时/自动更新流程；alpha/stable 不要依赖它。本仓库不使用 GitHub Actions 自动同步。

## 下载与安装：0.1.1-alpha.3（alpha 通道，2026-12-21 重发）

本 alpha 通道提供 main-based TeamHarness 0.1.1 栈（#1520 → #1506 → #1507）的 0.1.1-alpha.3 预发布包，可直接从本仓库下载安装；正式版本仍以 stable/beta 通道为准。`0.1.1-alpha.2` 保持在通道内用于回滚。

> 本版为**同版本重发**：首次发布（17:40Z）的包内含开发期内部引用；随后用清理后的公开树重建（18:02Z），并再次将 TeamHarness stack rebase 到当前 main `17f9571c6` 后重建（18:30Z，含 #1984 的 prompt/gateway 变更）。`commit` 与 sha256 均已更新（zip `2fbf7832…`、tar `0772b6e2…`）。已下载旧包的用户请按本页重新下载并按新 sha256 校验。

### 1. 选件（`releases/teamharness/0.1.1-alpha.3/`）

| 装什么 | 产物 | 说明 |
|---|---|---|
| QwenPaw 单插件包 | `teamharness-qwenpaw-0.1.1-alpha.3.zip` | 推荐；含 `plugin.json`、`plugin.py`、`task_trace.py` 与 TeamHarness 运行时 |
| QwenPaw 稳定名副本 | `teamharness-qwenpaw.zip` | 与上一行字节相同，便于脚本固定文件名 |
| runtime-neutral bundle | `teamharness.tar.gz` | 74 文件；不再包含 `scripts/install.sh` 与 QwenPaw adapter（adapter 已迁至 Harness 仓） |

### 2. 校验

`sha256sums.txt` 列出该版本**全部**产物；安装前务必校验：

```bash
sha256sum -c sha256sums.txt
```

### 3. 安装（QwenPaw worker）

```bash
BASE=https://raw.githubusercontent.com/LUOSENGWA/millforge/main/releases/teamharness/0.1.1-alpha.3
curl -fLO "$BASE/teamharness-qwenpaw-0.1.1-alpha.3.zip" -O "$BASE/sha256sums.txt"
sha256sum -c sha256sums.txt
unzip teamharness-qwenpaw-0.1.1-alpha.3.zip -d /tmp/teamharness-pkg
qwenpaw plugin install --force /tmp/teamharness-pkg/teamharness-qwenpaw-0.1.1-alpha.3
```

- zip 顶层为 `teamharness-qwenpaw-0.1.1-alpha.3/` 目录；`qwenpaw plugin install` 需要**解压后的目录**，直接对 zip 执行会报 `plugin.json not found`。
- 已有热更新脚本的 worker 可直接：`qwenpaw-teamharness-plugin-reload.sh --package <zip> --use-qwenpaw`（脚本会解压、安装并触发 `/api/teamharness/sync`）。
- QwenPaw 正在运行时 `plugin install` 会热加载；未运行时下次启动加载。
- `teamharness.tar.gz` 是 runtime-neutral bundle，**不能**再按旧 alpha.2 方式 `bash scripts/install.sh --adapter qwenpaw` 安装（新包无该脚本）。

#### 从 GitCode 镜像取包（可选）

`raw.gitcode.com` 对部分文件会返回 403/404；GitCode 的 git 内容可用，clone 后本地取包：

```bash
rm -rf /tmp/millforge-th
git clone --branch release/teamharness-0.1.1-alpha.3 --depth 1 https://gitcode.com/LUOSENGWA/Millforge.git /tmp/millforge-th
cd /tmp/millforge-th/releases/teamharness/0.1.1-alpha.3
sha256sum -c sha256sums.txt
unzip teamharness-qwenpaw-0.1.1-alpha.3.zip -d /tmp/teamharness-pkg
qwenpaw plugin install --force /tmp/teamharness-pkg/teamharness-qwenpaw-0.1.1-alpha.3
```

### 4. 来源与验证

- 插件树 commit：`e73cb1d0ff139290cc2ae6e6f65fc75ef337d4bc`（AgentTeams current main `17f9571c6` + rebased #1520 → #1506 → #1507，含 `0.1.1-alpha.3` 版本 bump、公开文本清理与 #1984 的 prompt/gateway 变更）。
- `teamharness.tar.gz`：上游 `build-plugin` workflow run `50869631752` 构建（74 files）。
- `teamharness-qwenpaw-*.zip`：同一插件树 + AgentTeams 固定 qwenpaw adapter（`0755be75de8eeed6535148aeb6f735f26a38e40f`，与基线 0.1.0 包同 adapter）通过 `build-qwenpaw-plugin.rb` 构建并校验。
- 已在 Mac 基线镜像（QwenPaw 2.2.2.post1 / TeamHarness 0.1.0）临时容器验证：`qwenpaw plugin validate`、loader smoke（loaded/enabled）、`qwenpaw plugin install` 与 reload 脚本均通过，版本 `0.1.1-alpha.3`。
- GitCode 镜像：`git clone --branch release/teamharness-0.1.1-alpha.3 --depth 1` 的 HEAD = `7be5022`，clone 内 `sha256sum -c` 全 OK；用 clone 出的 zip 在运行中 QwenPaw 上复测 `0.1.0 → alpha.3` 热升级、sync 200、回滚 0.1.0 通过。
- 并在**运行中的 QwenPaw 2.2.2.post1 实例**上验证：`0.1.0 → 0.1.1-alpha.3` 热升级（API hot-install + 零停机 workspace reload）、`/api/teamharness/sync` 返回 HTTP 200、以及回滚回 `0.1.0` 均成功（插件列表/已安装 `plugin.json` 版本均正确）。
- `release-manifest.json` 记录 commit 与全部产物 sha256；`releases/alpha/channels.json` 的 `latest=0.1.1-alpha.3`。

### 5. 自动更新路径（集群内 worker）

后端 module-update 读 `releases/<channel>/channels.json`；版本条目含 `artifacts`（name/sha256）、`requires`、`commit`、`published_at`、`deprecated`。本版 `requires` 为 `agentteams >=1.2.6 / contracts 1 / tool_schema 1`。

### 6. 已知限制

- alpha 是预发布：不建 GitHub Release，只提交索引与产物；`latest` 指本通道内最高版本。
- GitHub 与 GitCode 的 release 分支均已同步到 `7be5022`；GitCode main 仍 `58498e1`（待 release 分支合入后再同步 main）。`raw.gitcode.com` 对部分文件不可用，优先 GitHub raw 或 git clone。
- 上游 `build-plugin` workflow 暂只产 `teamharness.tar.gz`；QwenPaw zip 暂按 pinned adapter 补构建，待上游打包 fallback 补齐后改为 workflow 直接产出。
- `release-manifest.commit` 记录本版构建所用源码 commit；产物完整性以 sha256 校验为准。
