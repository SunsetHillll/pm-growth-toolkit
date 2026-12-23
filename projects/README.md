# 四个小项目

这个工具箱由四个可独立使用的小项目组成，点开即可查看功能、用法与示例输出。

| # | 小项目 | 一句话 | 入口 |
|---|---|---|---|
| ① | [方案生成器](./01-方案生成器.md) | 输入场景，自动产出定位/商业模式/冷启动/KPI/风险完整方案 | `python cli.py generate` |
| ② | [增长测算网页](./02-增长测算网页.md) | LTV/CAC、AARRR 漏斗、冷启动 ROI、盈亏平衡、ICE 打分，实时计算 | `python cli.py calc` |
| ③ | [Obsidian 同步](./03-Obsidian同步.md) | 按板块读取笔记 → 加 frontmatter → 生成作品集索引，默认只本地预览 | `python cli.py sync` |
| ④ | [面试辅助](./04-面试辅助.md) | 抽题、七步案例拆解框架、STAR 复盘，离线可用，可选 AI 点评 | `python cli.py interview` |

四个项目全部零第三方依赖、可离线运行，用 `python selftest.py` 一键自检。
