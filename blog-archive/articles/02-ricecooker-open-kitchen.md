# 饭宝重新开锅：四万多 USDT，后来去了哪儿？

[阅读原站及交互内容](https://weijia-lab.com/research/ricecooker-open-kitchen/)　｜　原站目录日期 2026-12-05

![《饭宝重新开锅：四万多 USDT，后来去了哪儿？》配图](../illustrations/ledger-cooker.jpg)

RICECOOKER OPEN KITCHEN · 2026.12.04

## 饭宝重新开锅

不开跟单，只开账本。

2022 年，一个合约账户先留下大幅盈利，又经历大幅回吐。四年后，把成交、费用和 AI 找因子时走过的弯路放在同一张研究桌上。

## 如果截图停在十二月四日

以下为 120 个有记录日的末次累计已实现损益，单位 USDT。九、十月缺记录，阴影处留白。

连线连接已观测日。下方高低点从更细的同秒流水重算，日末折线不会穿过所有盘中极值。无法据此还原账户权益和跟单者收益。

盘中累计高点 42,468.84

高点后低点 738.45

年内末次记录 6,251.87

## 把手续费放回去

全年 USDT 手续费吃掉毛已实现盈亏的 74.06%。另付 15.50129162 BNB，保留原币种。

选一个月

12 月：毛利 +5,693.73，手续费 −7,622.82，资金费 +44.66，净额 −1,884.43 USDT。

### 查看全年月度账本

| 月份 | 毛盈亏 | 手续费 | 资金费 | 净额 USDT |
| --- | --- | --- | --- | --- |
| 2022-01 | +4,726.94 | -1,488.00 | -7.97 | +3,230.97 |
| 2022-02 | +6,262.47 | -2,710.15 | -13.31 | +3,539.01 |
| 2022-03 | +6,454.61 | -1,193.17 | -14.67 | +5,246.77 |
| 2022-04 | -2,685.81 | -1,200.79 | +26.82 | -3,859.78 |
| 2022-05 | -2,695.96 | -80.20 | +8.78 | -2,767.38 |
| 2022-06 | +1,774.02 | -101.73 | -4.99 | +1,667.30 |
| 2022-07 | +7,088.29 | -1,030.06 | -55.45 | +6,002.78 |
| 2022-08 | +2,191.80 | -146.60 | -11.13 | +2,034.07 |
| 2022-09 | — | — | — | — |
| 2022-10 | — | — | — | — |
| 2022-11 | -4,462.15 | -2,457.71 | -37.57 | -6,957.43 |
| 2022-12 | +5,693.73 | -7,622.82 | +44.66 | -1,884.43 |

## 这笔数字是哪一种证据？

| 时间与实验 | 可以复查的结论 | 证据入口 |
| --- | --- | --- |
| 2022 真实成交 | 10,232 条成交记录对应 285 个已成交订单。 | [单账户导出 ↗](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/audit/account-check.json) |
| 2022 实际资金流水 | 已记录 USDT 净已实现损益 +6,251.87；另有 BNB 手续费。 | [单账户导出 ↗](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/data/2022-monthly.csv) |
| 2022 已见历史的模拟 | v9 保存表里，42 个完整费滑组合均值全负。原样重放在浮点比较处停止。 | [开发期回测 ↗](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/audit/2026-12-04.md) |
| 2025—2026 样本外 | F03 的 42 个双周，有 44.35% 的净额来自收益最高的两期。 | [样本外验证 ↗](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/data/c2-oos-periods.csv) |
| 2026 年 9–10 月历史 | B7 八周 −438.34 bp；F09 三个双周 +571.36 bp。两者的市场窗口重叠。 | [报告称密封留出 ↗](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/data/holdout-periods.csv) |
| 2026 年 11 月模拟 | 独立的日频 v2 快照有一条账内确认预测，零个评分。 | [前瞻模拟 ↗](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/audit/2026-12-04.md) |
| 12 月 1–2 日 UTC | F09 的首份 Binance 报价轨道估值 −71.20 bp。26 小时内零个完整持有期。 | [前瞻纸面估值 ↗](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/data/shadow-snapshot.csv) |
| 新因子实盘 | 本次没有找到可核实的新因子实盘账户收益。 | [真实实盘待补 ↗](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/ARCHIVE.md) |

### 169 个主检验的去向

157 项淘汰，9 项未定，2 项取得内部候选资格。另有 1 项通过长历史初筛，随后留出被拒。14 份账本的市场、样本长度和门槛不同。

查看判定

[查看完整 CSV ↗](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/data/candidate-index.csv)

## 从一个可以算错的问题读起

- [标着「0 秒」的报价，晚了多久？](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/articles/05-zero-seconds.md)

- [一个人和超级智能能做到什么？](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/articles/01-human-and-ai.md)

- [同一批成交，换一只钟](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/articles/02-clocks.md)

- [两只信封，里面是同一段秋天](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/articles/03-two-envelopes.md)

- [让数据迟到三天](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/articles/04-three-days.md)

## 公开审阅挑战

首版把收益最高的两期写成了时间最早的两期。前者贡献 44.35%，后者只有 11.10%。[自己排一次序 ↗](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/data/c2-oos-periods.csv)

你发现了不同的数字？请给出文件名、计算方法和差值，仅附汇总。每次更正保留原提交。

[查看开放问题与提交方式 ↗](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/AUDIT-CHALLENGE.md)
