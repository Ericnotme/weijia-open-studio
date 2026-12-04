# 数据口径与来源

2026-12-04 第二次核验补入 [原目录副本的重放方法](audit/mac-snapshot.md) 和 [纸面估值 CSV](data/shadow-snapshot.csv)。表中时间为 UTC，末列单位 bp（1 bp = 0.01 个百分点）。两所报价各为首次和第二次采样，理论成本情景另列。

## 2022 数据

来源：2022 年 Binance Futures 成交、资金流水和订单历史导出；先前对账记录为 10,232 成交行、15,578 流水行和 537 订单行（285 个已成交订单，209 取消，43 过期）。先前逐订单对账报告成交量、加权成交价、成交额零不匹配。本次公开版不含这些逐笔底稿，因此读者可核验公开汇总的算术和图表，不能独立核实全量成交完整性或交易所签名。

- 时区 UTC+8，已记录期为 2022-01-01 至 2022-12-27。
- 已记录 USDT 净已实现损益 = USDT REALIZED_PNL + COMMISSION + FUNDING_FEE；三者按现金流正负号加总。资金划转排除。BNB 手续费另列，历史兑换率未知。
- 日表仅包含实际有 USDT 损益记录的日期，每日末次累计值四舍五入到 0.01 USDT；非连续账户净值。月表保留 8 位小数；9/10 月损益字段空白。图表在无记录月断开，不插值为真实收益。
- 盘中高低来自按同秒汇总的事件级累计已记录损益；不一定等于日末点。为降低重新识别风险，事件级数据不公开。
- 期初权益、浮动盈亏、完整外部现金流、实际杠杆、TraderWagon 组合映射及跟单者收益未完整核实，不能计算 ROI、权益最大回撤或亏损人数比例。历史跟单经历属于作者自述，不作为精确统计。

## 研究来源及证据边界

以下是已读取的报告副本名称与 SHA-256（不包含源码/全量报告、不是可信第三方时间戳，不证明原实验可复现）：

| 报告 | SHA-256 |
|---|---|
| autonomous_campaign_final.md | c07fd96425eb066b76f97ef4919f905ffd8ad38b9b4b00e7e4a7f8ca71d9054c |
| campaign2_final.md | e917acf23fcfa2c85072f475b91d1d15e1414cb6e3e4f84eab17d038c5fdd204 |
| batch_09_summary.md | e23e50567930a95b791ef4cb2d41a1a85df86509c56cdf59549fcaa06039d7be |
| batch_10_exogenous_summary.md | da42402ebd79b677ffda8c7bcc8e7956e9270cdbea89fae37cd6b50c9024942a |
| batch_11_blueocean_summary.md | 4742f6c30032ecae6cfd38e198245f3560e25f3453a8cdced4dbb2d342f1cc40 |
| batch_12_blueocean_summary.md | 57192d0549b155ede33145c60967d24f671ea8b67a77b6858600a01e144e2925 |
| holdout_final_verdict_AUTO_R3_F09.md | d03b117df8b1af0c2405ce097d799ed847286daf55dc9b1632038f6c5e0b69cb |
| holdout_final_verdict_B7_2.md | 7b887d6ca8484fadaf6d6f52350aac653c35a5ea9fe4722371d553679d3f0ed4 |

研究指标从报告摘录，非重新运行或外部独立审计。不同实验家族不可混合计算多重检验；公开持有期回报不等于实盘绩效。仅发表历史回测结果及限制，不公开新信号公式或持仓权重。原报告与未来复现所需冻结代码、依赖、数据许可证及下载校验仍待连接原项目核实。