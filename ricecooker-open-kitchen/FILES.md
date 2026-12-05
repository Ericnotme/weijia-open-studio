# 文件清单 · 2026-12-04

[Mac 副本核验](audit/mac-snapshot.md) · [169 条主检验](data/candidate-index.csv) · [26 小时纸面估值](data/shadow-snapshot.csv) · [机器核验收据](audit/mac-replay.json) · [持有人离线重放程序](scripts/replay_mac_campaigns.py) · [纪录片第五篇](articles/05-zero-seconds.md)

| 阅读或复核目的 | 文件 |
|---|---|
| 研究主页、时间线、范围及未解决问题 | [README](README.md)、[ARCHIVE](ARCHIVE.md)、[METHODS](METHODS.md)、[RESEARCH](RESEARCH.md) |
| 账本、曲线、哈希、失败重放及更正 RC-001 至 RC-004 | [本次审计](audit/2026-12-04.md)、[账户输出](audit/account-check.json)、[底稿指纹](audit/source-fingerprints.json)、[本版公开文件完整性清单](audit/public-files.sha256) |
| 原公开数据 | [日末累计值](data/2022-daily.csv)、[分币种月度汇总](data/2022-monthly.csv)、[六个家族汇总](data/research-families.csv)、[两项留出逐期记录](data/holdout-periods.csv) |
| 本次补充数据 | [十四份账本的 169 条主判定](data/candidate-index.csv)、[C2 样本外双周](data/c2-oos-periods.csv)、[JSON-LD 目录](data/catalog.jsonld) |
| 传播图原文件 | [累计已实现损益 PNG](charts/2022-pnl-card.png)、[手续费 PNG](charts/2022-fees-card.png)、[首发 SVG](charts/2022-recorded-pnl.svg) |
| 复算与绘图 | [原核验程序](verify.py)、[公开复核](scripts/check_public.py)、[持有人账户复核](scripts/check_owner_exports.py)、[私有研究账本复核](scripts/check_private_ledgers.py)、[绘图](scripts/draw_charts.py) |
| 系列正文、标题与审阅摘要 | [首篇](articles/01-human-and-ai.md)、[时钟](articles/02-clocks.md)、[信封](articles/03-two-envelopes.md)、[三天](articles/04-three-days.md)、[23 个选题](articles/STORY-DESK.md)、[原选题](STORIES.md)、[English abstract](ABSTRACT.en.md) |
| 可离线打开的研究专题 | [web/index.html](web/index.html)；下载此单文件即可使用图表、月份选择和候选筛选。证据链接联网时指向 GitHub |
| 公开反馈 | [Audit Challenge](AUDIT-CHALLENGE.md)、[传播实验设计](../viral-lab/ricecooker/README.md) |

老群道歉信与四个平台文案作为私人待发布稿另交作者。GitHub 仅收录研究材料及传播实验设计。

补充专辑：[核账现场手记与文件导航](field-notes/README.md) · [专辑文件校验清单](field-notes/SHA256SUMS)。

2026-12-05 增补。[官网研究专题源文件](field-notes/index.html) · [运行器复测](audit/2026-12-05-runner.md)。

2026-12-05 第二次增补。[七处区间末位差异的对照实验](audit/2026-12-05-runner.md) · [离线复算脚本](scripts/check_interval_rounding.py)。旧版文件表曾将新版总索引标作九家族，本次据总表更正。
