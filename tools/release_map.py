#!/usr/bin/env python3
"""Validate and render the Millforge release map.

The map records one row per release train and encodes the channel rules:
  alpha  = unmerged PRs (branch/PR head commits), never main
  beta   = merged main only (legacy beta rows are marked)
  stable = AgentTeams release tag, rebuilt from the tag (transitional rows must be marked)
  one version ships once; republish/transitional exceptions need explicit blocks
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP_PATH = ROOT / "releases" / "release-map.json"
MD_PATH = ROOT / "releases" / "RELEASE-MAP.md"
CHANNELS = {name: ROOT / "releases" / name / "channels.json" for name in ("alpha", "beta", "stable")}
MODULES = ("teamharness", "agentteams-matrix")


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def gh_pr_state(repo: str, pr: int) -> str:
    out = subprocess.run(
        ["gh", "pr", "view", str(pr), "--repo", repo, "--json", "state", "--jq", ".state"],
        capture_output=True, text=True, check=False,
    )
    return out.stdout.strip() if out.returncode == 0 else ""


def validate(check_github: bool = False):
    errors: list[str] = []
    warnings: list[str] = []
    data = load_json(MAP_PATH)
    channels = {name: load_json(path) for name, path in CHANNELS.items()}
    releases = data.get("releases", [])
    by_train: dict[str, dict] = {}
    for row in releases:
        train = row.get("train", "")
        if train in by_train:
            errors.append(f"duplicate train {train}")
        by_train[train] = row
    for ch, idx in channels.items():
        for module in MODULES:
            versions = idx.get("modules", {}).get(module, {}).get("versions", {})
            if "0.1.2" in versions:
                errors.append(f"0.1.2 must stay local (TaskForge) and not appear in {ch}")
            latest = idx.get("modules", {}).get(module, {}).get("latest")
            if latest and latest not in by_train:
                errors.append(f"{ch}/{module} latest {latest} missing from release-map")
    for row in releases:
        train = row.get("train", "")
        ch = row.get("channel")
        src = row.get("source", {})
        status = row.get("status", "")
        current_shas = {a.get("sha256") for a in row.get("artifacts", [])}
        if ch == "alpha":
            if src.get("kind") != "unmerged-prs":
                errors.append(f"{train}: alpha source must be unmerged-prs")
            if not src.get("prs") or not src.get("integration_commit"):
                errors.append(f"{train}: alpha row needs prs + integration_commit")
            if "-alpha." not in train:
                errors.append(f"{train}: alpha version must contain -alpha.N")
            rep = row.get("republish") or {}
            if rep.get("is_republish"):
                prev = rep.get("previous") or []
                if not prev:
                    errors.append(f"{train}: republish block has no previous entry")
                for item in prev:
                    for art in item.get("artifacts", []):
                        if art.get("sha256") in current_shas:
                            errors.append(f"{train}: republish previous sha equals current")
                    for apath in item.get("archive", []):
                        if not (ROOT / apath).is_file():
                            errors.append(f"{train}: archived republish file missing: {apath}")
            elif len(rep.get("history_commits", [])) > 1:
                errors.append(f"{train}: multiple alpha builds without republish block")
            if check_github:
                for p in src.get("prs", []):
                    state = gh_pr_state(p.get("repo", ""), int(p.get("pr", 0)))
                    if state and state != "OPEN":
                        errors.append(f"{train}: alpha PR {p.get("repo")}#{p.get("pr")} is {state}, expected OPEN")
        elif ch == "beta":
            if status == "legacy":
                if src.get("kind") != "legacy-release-branch":
                    errors.append(f"{train}: legacy beta must use legacy-release-branch")
            else:
                if src.get("kind") != "merged-main":
                    errors.append(f"{train}: beta source must be merged-main")
                if not src.get("prs"):
                    errors.append(f"{train}: beta row needs merged PRs")
                if check_github:
                    for p in src.get("prs", []):
                        state = gh_pr_state(p.get("repo", ""), int(p.get("pr", 0)))
                        if state and state != "MERGED":
                            errors.append(f"{train}: beta PR {p.get("repo")}#{p.get("pr")} is {state}, expected MERGED")
            if "-beta." not in train:
                errors.append(f"{train}: beta version must contain -beta.N")
        elif ch == "stable":
            if "-" in train:
                errors.append(f"{train}: stable version must not be a prerelease")
            if src.get("kind") == "at-tag":
                if not src.get("tag") or not src.get("tag_commit"):
                    errors.append(f"{train}: stable at-tag needs tag + tag_commit")
                if src.get("tag_commit") != row.get("core_commit"):
                    errors.append(f"{train}: stable core_commit must equal tag_commit")
            elif src.get("kind") == "transitional":
                if not (row.get("transitional") or {}).get("rebuild_from_next_tag"):
                    errors.append(f"{train}: transitional stable needs rebuild_from_next_tag")
            else:
                errors.append(f"{train}: stable source must be at-tag or transitional")
        elif ch is None:
            if train != "0.1.2" or src.get("kind") != "local-taskforge":
                errors.append(f"{train}: only 0.1.2 local-taskforge may omit channel")
        else:
            errors.append(f"{train}: unknown channel {ch}")
        for art in row.get("artifacts", []):
            module = art.get("module", "")
            name = art.get("name", "")
            path = ROOT / "releases" / module / train / name
            if not path.is_file():
                errors.append(f"{train}: artifact missing {module}/{train}/{name}")
            elif sha256(path) != art.get("sha256"):
                errors.append(f"{train}: artifact sha mismatch {module}/{name}")
        if ch in channels:
            for module in MODULES:
                latest = channels[ch]["modules"].get(module, {}).get("latest")
                if latest != train:
                    continue
                entry = channels[ch]["modules"][module]["versions"].get(train, {})
                expected = {a["name"]: a["sha256"] for a in row.get("artifacts", []) if a.get("module") == module}
                actual = {a["name"]: a["sha256"] for a in entry.get("artifacts", [])}
                if expected != actual:
                    errors.append(f"{train}: {ch}/{module} channel artifacts differ from map")
                if entry.get("commit") and row.get("core_commit") and entry["commit"] != row["core_commit"]:
                    errors.append(f"{train}: {ch}/{module} channel commit != map core_commit")
                mpath = ROOT / "releases" / module / train / "release-manifest.json"
                if not mpath.is_file():
                    errors.append(f"{train}: missing manifest {module}")
                    continue
                man = load_json(mpath)
                if man.get("version") != train:
                    errors.append(f"{train}: manifest version mismatch {module}")
                if man.get("commit") and row.get("core_commit") and man["commit"] != row["core_commit"]:
                    errors.append(f"{train}: manifest commit != map core_commit ({module})")
                if row.get("harness_revision") and (man.get("harness") or {}).get("revision") != row["harness_revision"]:
                    errors.append(f"{train}: manifest harness revision mismatch ({module})")
                qpin = (row.get("adapter") or {}).get("qwenpaw_revision")
                if qpin and (man.get("qwenpaw") or {}).get("revision") != qpin:
                    errors.append(f"{train}: manifest qwenpaw pin mismatch ({module})")
    for ch in ("alpha", "stable"):
        for module in MODULES:
            latest = channels[ch]["modules"].get(module, {}).get("latest")
            row = by_train.get(latest)
            if not row or row.get("channel") != ch:
                errors.append(f"{ch}/{module} latest {latest} has no matching current row")
    return errors, warnings, data


def render(data: dict) -> str:
    out = [
        "# Release Map（一页发布清单 / 顶层 release 映射）",
        "",
        "> 由 `releases/release-map.json` 生成；改动请改 JSON 后执行 `python3 tools/release_map.py --check --render`。",
        "",
        "## 规则",
        "",
        "- **alpha = 未合并 PR**：不发 main；产物记录 PR head/分支 commit；不建 GitHub Release。",
        "- **beta = 已合 main**：不发未合并代码；beta 不能直接当 stable。",
        "- **stable = AgentTeams 发版（tag）**：从 AT release tag 重建；当前过渡行必须标记。",
        "- **同一版本只发一次，产物不改写；重发=升号**；例外必须写 `republish`/`transitional` 块。",
        "- `0.1.2` 锁 TaskForge/service 本地线（AT 1.3.2），不进 Millforge。",
        "",
        "## 当前映射",
        "",
        "| train / 版本 | channel | source | AT 基线/tag | TH/MX | adapter / Harness | Core commit | 产物 sha256 | 镜像/CRD | 状态/例外 |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for row in data.get("releases", []):
        train = row.get("train", "")
        ch = row.get("channel") or "—"
        src = row.get("source", {})
        at = row.get("at", {})
        mods = row.get("modules", {})
        adapter = row.get("adapter", {})
        at_txt = at.get("tag") or (at.get("main_commit", "")[:9] + (f" ({at.get("describe", "")})" if at.get("describe") else "")) or "—"
        src_txt = src.get("kind", "")
        if src.get("prs"):
            src_txt += " " + ", ".join(f"#{p.get("pr")}" for p in src["prs"])
        if (src.get("harness") or {}).get("prs"):
            src_txt += " + harness " + ", ".join(f"#{p.get("pr")}" for p in src["harness"]["prs"])
        if src.get("release_branch"):
            src_txt += " " + src["release_branch"]
        mods_txt = f"TH {mods.get("teamharness", "—")} / MX {mods.get("agentteams-matrix", "—")}"
        ah_txt = f"adapter {adapter.get("qwenpaw", "—")} / H {str(row.get("harness_revision") or "—")[:9]}"
        arts = row.get("artifacts", [])
        art_txt = "<br>".join(f"{a["module"]}: `{a["sha256"][:12]}…`" for a in arts) or "—"
        imgs = row.get("images", {})
        img_txt = "<br>".join(f"{k}: `{v.get("digest", "")[:19]}…`" for k, v in imgs.items()) or "—"
        if row.get("crd"):
            img_txt += f"<br>CRD `{row["crd"].get("workers", "")[:12]}…`"
        ex = []
        if (row.get("republish") or {}).get("is_republish"):
            ex.append("republish")
        if (row.get("transitional") or {}).get("rebuild_from_next_tag"):
            ex.append("transitional→AT tag")
        if row.get("status"):
            ex.append(row["status"])
        out.append(f"| `{train}` | {ch} | {src_txt} | {at_txt} | {mods_txt} | {ah_txt} | `{str(row.get("core_commit") or "—")[:9]}` | {art_txt} | {img_txt} | {"; ".join(ex) or "—"} |")
    out += ["", "## 例外与历史", ""]
    for row in data.get("releases", []):
        rep = row.get("republish") or {}
        tr = row.get("transitional") or {}
        if rep.get("is_republish"):
            out.append(f"- **{row["train"]} ({row.get("channel") or "local"})** republish：{rep.get("reason", "")}（{rep.get("date", "")}）；旧 commit：{", ".join(rep.get("history_commits", []) or [str(rep.get("previous_commit", ""))])}")
        if tr.get("rebuild_from_next_tag"):
            out.append(f"- **{row["train"]} stable** transitional：{tr.get("reason", "")}；待含合并 PR 的下一个 AT tag 重建。")
        if row.get("legacy"):
            out.append(f"- **{row["train"]}** legacy：{row.get("note", "")}")
        if row.get("channel") is None:
            out.append(f"- **{row["train"]}** local-only：{row.get("note", "")}")
    out += [
        "",
        "## 校验",
        "",
        "```bash",
        "python3 tools/release_map.py --check --render   # 结构/哈希/通道/例外规则",
        "python3 tools/release_map.py --check --github   # 额外核对 alpha PR 仍未合并、beta PR 已合 main",
        "```",
        "",
    ]
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="validate (default)")
    ap.add_argument("--render", action="store_true", help="write releases/RELEASE-MAP.md")
    ap.add_argument("--github", action="store_true", help="also check PR states via gh")
    args = ap.parse_args()
    errors, warnings, data = validate(check_github=args.github)
    for w in warnings:
        print("WARN:", w)
    for e in errors:
        print("ERROR:", e)
    if errors:
        print(f"release-map: {len(errors)} error(s)")
        return 1
    if args.render:
        MD_PATH.write_text(render(data), encoding="utf-8")
        print(f"release-map: OK; rendered {MD_PATH.relative_to(ROOT)}")
    else:
        print("release-map: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
