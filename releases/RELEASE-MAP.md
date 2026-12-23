# Release Map（一页发布清单 / 顶层 release 映射）

> 由 `releases/release-map.json` 生成；改动请改 JSON 后执行 `python3 tools/release_map.py --check --render`。

## 规则

- **alpha = 未合并 PR**：不发 main；产物记录 PR head/分支 commit；不建 GitHub Release。
- **beta = 已合 main**：不发未合并代码；beta 不能直接当 stable。
- **stable = AgentTeams 发版（tag）**：从 AT release tag 重建；当前过渡行必须标记。
- **同一版本只发一次，产物不改写；重发=升号**；例外必须写 `republish`/`transitional` 块。
- `0.1.2` 锁 TaskForge/service 本地线（AT 1.3.2），不进 Millforge。

## 当前映射

| train / 版本 | channel | source | AT 基线/tag | TH/MX | adapter / Harness | Core commit | 产物 sha256 | 镜像/CRD | 状态/例外 |
|---|---|---|---|---|---|---|---|---|---|
| `0.1.1-alpha.3` | alpha | unmerged-prs #1520, #1506, #1515, #1858, #1998, #2002, #1988, #2004 + harness #81, #82, #83, #84, #86 | 89d01b83d (v1.3.0-41-g89d01b83d) | TH 0.1.1-alpha.3 / MX 0.1.1-alpha.3 | adapter 0.1.0 / H 60d6268ca | `68edbb9d3` | teamharness: `087351cadd1c…`<br>teamharness: `087351cadd1c…`<br>teamharness: `ec0b7b3772bd…`<br>agentteams-matrix: `02c195a6d2da…`<br>agentteams-matrix: `63b87aac0b6b…` | controller: `sha256:f4631022583b…`<br>harness: `sha256:9d90411de777…`<br>CRD `c6a5ff5bc0fd…` | republish; current |
| `0.1.0` | stable | transitional #83, #81, #1988 | v1.3.0 | TH 0.1.0 / MX 0.1.0 | adapter 0.1.0 / H f976de808 | `364d60de7` | teamharness: `2ed541e2618c…`<br>teamharness: `2ed541e2618c…`<br>teamharness: `06ea645e3c8c…`<br>agentteams-matrix: `9b0261e59b84…`<br>agentteams-matrix: `431971e6dfe9…` | — | republish; transitional→AT tag; current-transitional |
| `0.1.1-beta.1` | beta | legacy-release-branch release/teamharness-0.1.1-beta.1-20261109 | — | TH 0.1.1-beta.1 / MX 0.1.1-beta.1 | adapter — / H — | `9a25eb6a8` | teamharness: `a91de88f1720…`<br>teamharness: `a91de88f1720…`<br>teamharness: `037be37dfcda…`<br>agentteams-matrix: `5e0b2b8c5e2a…`<br>agentteams-matrix: `e1da5da3316c…` | — | legacy |
| `0.1.2` | — | local-taskforge | — | TH 0.1.2 / MX 0.1.2 | adapter — / H — | `—` | — | — | local-only |

## 例外与历史

- **0.1.1-alpha.3 (alpha)** republish：no deployed users; pre-merge alpha preview refresh on current main 89d01b83d + rebased PRs (incl. #1515/#1988) + environment-fingerprint #86/#2004; images unchanged local-test（2026-12-23）；旧 commit：a8ec9aa, 7ccf39c, 6dba282, 0b61426
- **0.1.0 (stable)** republish：no deployed users; stable 0.1.0 refreshed with adapter 0.1.0 + native packaging（2026-12-22）；旧 commit：58498e178fd8b236c7df68b9e4c66b7e88e30f03
- **0.1.0 stable** transitional：current 0.1.0 stable is based on main v1.3.0-38 plus unmerged PRs (#83/#81/#1988); rebuild from the next AT tag that includes the merged PRs；待含合并 PR 的下一个 AT tag 重建。
- **0.1.1-beta.1** legacy：legacy beta line (2026-11-09); source branch was not pushed; next beta = 0.1.1-beta.2 from merged main after review
- **0.1.2** local-only：TaskForge/service local line; locked; not distributed via Millforge; 0.1.2 must not appear in channels

## 校验

```bash
python3 tools/release_map.py --check --render   # 结构/哈希/通道/例外规则
python3 tools/release_map.py --check --github   # 额外核对 alpha PR 仍未合并、beta PR 已合 main
```
