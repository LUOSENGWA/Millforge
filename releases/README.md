> **发布映射（2026-12-23）**：固定格式一页清单见 [RELEASE-MAP.md](RELEASE-MAP.md)，机器可读数据见 [release-map.json](release-map.json)，校验/生成 `python3 tools/release_map.py --check --render`。通道规则：alpha=未合并 PR、beta=已合 main、stable=AT release tag；同一版本只发一次、重发=升号，例外须写明 republish/transitional。历史被替换的 alpha.3 产物存于 `releases/archive/`，不参与 channel。

# releases/ — 模块分发镜像（alpha / beta / stable）

本目录是**模块产物的分发镜像**（`teamharness` / `agentteams-matrix` / `qwen-code-bridge` / `taskforge`）。

**stable（当前 0.1.0，过渡例外，2026-12-23）**：`teamharness` 与 `agentteams-matrix` 均为 0.1.0；当前发布 `42aba1a` 基于 main `364d60de7`（v1.3.0-38）+ 未合并 PR（#83/#81/#1988），不是从 AT tag 重建的正式 stable；待含合并 PR 的下一个 AT tag 重建（见 [RELEASE-MAP.md](RELEASE-MAP.md) 的 transitional 行）。历史 stable 曾来自 AT v1.2.6 tag `9301e533e`，条目在 `releases/stable/channels.json`。

**legacy beta（2026-11-09）：`teamharness` / `agentteams-matrix` 均为 `0.1.1-beta.1`** —— 来自上游 main `41ef2358a` + 版本 bump（release 分支 `9a25eb6a8`），包含上游 #1512 与 #1557；产物在 `releases/teamharness/0.1.1-beta.1/`、`releases/agentteams-matrix/0.1.1-beta.1/`，条目在 `releases/beta/channels.json`（`pluginId=agentteams-matrix-channel`，含 `requires`/`commit`/`published_at`/`deprecated`）。上一版 `0.1.0` 保留作回滚点；stable 仍为 `0.1.0`。

**stable 新增（2026-11-08）：`qwenpaw-qwencode-bridge` 0.3.0** —— 来自上游 `agentscope-ai/AgentTeams#1411` 合并提交 `c31dc45df`（`plugins/qwen-code-bridge`），**版本取上游清单 0.3.0，不做发布侧篡改**。产物 `qwenpaw-qwencode-bridge-0.3.0.zip`（34 文件，根 `qwen-code-bridge/`，已排除 tests/pycache/web-shell-dist），`pluginId=qwen-code-bridge`，模块文档见 `releases/qwenpaw-qwencode-bridge/README.md`。alpha/beta 通道已开同模块（`latest: null`），后续版本直接落位即可。

**当前 alpha（2026-12-23）**：`teamharness` 与 `agentteams-matrix` 均为 `0.1.1-alpha.3`，产物位于 `releases/teamharness/0.1.1-alpha.3/` 与 `releases/agentteams-matrix/0.1.1-alpha.3/`，条目在 `releases/alpha/channels.json`；当前预览刷新 `e211224` = 新 main `89d01b83d` + rebase 后未合 PR + Harness `60d6268`，旧 `0b61426`/`6dba282` 产物归档于 `releases/archive/`。**以 [RELEASE-MAP.md](RELEASE-MAP.md) 为准**（版本映射、republish/transitional 例外与完整 sha256）。

它不是构建目录：产物由上游仓库（AgentTeams 的发布 workflow）构建，本目录只承载**可下载的副本 + 索引**。**不做自动同步**；索引由发布操作/人工提交，前端按 channel 检查更新。

> 为什么放仓库内容而不是只依赖 GitHub Releases：普通 git 镜像（包括没有 release 镜像能力的 GitCode）只同步仓库内容。放这里，GitHub 与 GitCode 两侧都能用同一套 `raw` URL 拉取。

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

## 下载与安装：0.1.1-alpha.2（alpha 通道）

本 alpha 通道提供已验收的 TeamHarness/Matrix 版本，可直接从本仓库下载安装；正式版本仍以 stable 通道为准。

### 1. 选件

| 装什么 | 下载路径（`releases/<module>/0.1.1-alpha.2/`） |
|---|---|
| TeamHarness 整包 | `teamharness.tar.gz`（含 `scripts/install.sh`、`mcp/`、`contracts/`、各运行时适配器） |
| TeamHarness 单插件包（QwenPaw） | `teamharness-qwenpaw-0.1.1-alpha.2.zip` |
| AgentTeams Matrix 整包 | `agentteams-matrix.tar.gz`（含 `scripts/install.sh`、`core/`、`contracts`、三适配器） |
| AgentTeams Matrix 单插件包（QwenPaw channel） | `agentteams-matrix-channel-0.1.1-alpha.2.zip` |

### 2. 校验

`sha256sums.txt` 列出该版本**全部**产物；只下载其中一个时，按行校验：

```bash
grep ' teamharness.tar.gz$' sha256sums.txt | sha256sum -c
```

### 3. 安装（QwenPaw 为例）

```bash
tar xzf teamharness.tar.gz
QWENPAW_WORKING_DIR="${QWENPAW_WORKING_DIR:-$HOME/.qwenpaw}" bash scripts/install.sh --adapter qwenpaw
# agentteams-matrix 同理：tar xzf agentteams-matrix.tar.gz && bash scripts/install.sh --adapter qwenpaw
```

重跑安装是幂等的（按内容哈希只改变化文件）；卸载用同目录 `scripts/uninstall.sh`。

### 4. 自动更新路径（集群内 worker）

后端 module-update 读 `releases/<channel>/channels.json`：`agentteams-matrix` 条目带 `kind=bundle` + `pluginId=agentteams-matrix-channel`，版本条目含 `artifacts`（name/sha256）、`requires`、`commit`、`published_at`、`deprecated`。

### 5. 已知限制

- alpha 是预发布：不建 GitHub Release，只提交索引与产物；`latest` 指本通道内最高版本。
- `release-manifest.commit` 记录本版构建所用源码提交；产物完整性以 sha256 校验为准（同一 sha256 在 GitHub/GitCode 两个源出现即视为同一件）。
