"""Obsidian → GitHub 作品集同步工具。

读取 Obsidian vault 中指定板块的 Markdown 笔记，转成作品集案例索引
（自动加 frontmatter、生成目录页），可选推送到 GitHub 仓库。

默认只生成/预览，不联网；加 --push 才会调用 git 推送（需已配置 SSH 或 token）。

用法:
    python cli.py sync --vault "/Users/.../Obsidian Vault" \
        --sections "商业模式" --out ./portfolio_out
    python cli.py sync --vault "..." --sections "商业模式" --out ./out --push \
        --repo "git@github.com:SunsetHillll/portfolio.git"
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path


def safe_name(name: str) -> str:
    """把文件名清理成适合作品集展示的名字。"""
    return re.sub(r'[\\/:*?"<>|]', "-", name).strip()


def slugify(text: str) -> str:
    """生成 Markdown 锚点链接用的百分比编码文件名。"""
    from urllib.parse import quote
    return quote(text, safe="")


def collect_notes(vault: Path, sections: list[str]) -> list[Path]:
    notes: list[Path] = []
    for sec in sections:
        folder = vault / sec.strip()
        if not folder.is_dir():
            continue
        notes.extend(sorted(folder.glob("*.md")))
    return notes


def ensure_frontmatter(text: str, section: str) -> str:
    if text.lstrip().startswith("---"):
        return text
    fm = f"---\ntags:\n  - 作品集\n  - {section}\nsource: obsidian/{section}\n---\n\n"
    return fm + text


def build_index(notes_by_section: dict[str, list[str]]) -> str:
    lines = ["# 作品集索引", "", "> 由 `pm-growth-toolkit` 从 Obsidian 自动同步生成", ""]
    for sec, files in notes_by_section.items():
        lines.append(f"## {sec}")
        lines.append("")
        if not files:
            lines.append("_（该板块暂无笔记）_")
        else:
            for f in files:
                lines.append(f"- [{f}](./{slugify(sec)}/{slugify(f)}.md)")
        lines.append("")
    return "\n".join(lines) + "\n"


def sync(
    vault: str,
    sections: list[str],
    out: str,
    push: bool = False,
    repo: str = "",
) -> dict:
    vault_path = Path(vault).expanduser()
    out_path = Path(out).expanduser()
    out_path.mkdir(parents=True, exist_ok=True)

    notes = collect_notes(vault_path, sections)
    notes_by_section: dict[str, list[str]] = {s.strip(): [] for s in sections}

    for note in notes:
        sec = note.parent.name
        dest_dir = out_path / sec
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / note.name
        content = ensure_frontmatter(note.read_text(encoding="utf-8"), sec)
        dest.write_text(content, encoding="utf-8")
        notes_by_section[sec].append(safe_name(note.stem))

    (out_path / "README.md").write_text(build_index(notes_by_section), encoding="utf-8")

    result = {"copied": len(notes), "sections": {k: len(v) for k, v in notes_by_section.items()}, "out": str(out_path)}

    if push:
        if not repo:
            raise ValueError("--push 需要 --repo 指定远端地址")
        _git_publish(out_path, repo)
        result["pushed"] = repo

    return result


def _git_publish(folder: Path, repo: str) -> None:
    def run(*args: str) -> None:
        subprocess.run(["git", *args], cwd=folder, check=True)

    if not (folder / ".git").exists():
        run("init", "-b", "main")
    run("add", "-A")
    subprocess.run(
        ["git", "-c", "user.name=pm-toolkit", "-c", "user.email=toolkit@local", "commit", "-m", "chore: sync from obsidian"],
        cwd=folder,
        check=False,
    )
    existing = subprocess.run(["git", "remote"], cwd=folder, capture_output=True, text=True).stdout.strip()
    if "origin" in existing.splitlines():
        run("remote", "set-url", "origin", repo)
    else:
        run("remote", "add", "origin", repo)
    run("push", "-u", "origin", "main", "--force")


if __name__ == "__main__":
    print(sync("~/Documents/Obsidian Vault", ["商业模式"], "/tmp/obsidian-portfolio-preview"))
