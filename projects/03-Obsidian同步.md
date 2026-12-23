# ③ Obsidian 同步

**按板块读取 Obsidian 笔记 → 自动加 frontmatter → 生成作品集索引；默认只本地预览，不联网。**

## 功能

- 指定一个或多个板块目录，批量收集 `.md` 笔记。
- 自动补 YAML frontmatter（标签、来源板块），不破坏已有 frontmatter。
- 生成带相对链接的作品集索引页 `README.md`，文件名自动做 URL 编码。
- 默认只写本地输出目录；只有显式加 `--push` 才执行 git 初始化、提交、推送，避免私人笔记误上传。

## 用法

```bash
# 本地预览（安全，不联网）
python cli.py sync \
  --vault "~/Documents/Obsidian Vault" \
  --sections "商业模式" \
  --out ./portfolio_out

# 确认无误后再推送（需 --repo 指定远端）
python cli.py sync --vault "..." --sections "商业模式" \
  --out ./portfolio_out --push --repo "git@github.com:SunsetHillll/portfolio.git"
```

## 代码与示例

- 源码：`modules/obsidian_sync.py`
- 示例索引输出：[sync-index-sample.md](../examples/sync-index-sample.md)
