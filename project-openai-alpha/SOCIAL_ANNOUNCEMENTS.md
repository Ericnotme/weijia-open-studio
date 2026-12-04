# Launch announcement drafts — One Human, Two Superintelligences

Do not publish on Xiaohongshu. These are drafts for X and the old Ricecooker Telegram channel. The apology to former followers remains a separate communication.

## X thread (English)

**1/4**  
One human. Two superintelligences. 450 tests. Zero stage candidates.

I asked GPT-6.2 to independently search for cross-sectional crypto-market factors, using a frozen 30 × 3 × 5 test matrix.

The point wasn't to manufacture a winner. It was to see what survives an attempt to falsify it.

**2/4**  
Discovery (2023–2024):  
• 450 configurations run  
• 174 positive cumulative net returns  
• 10 positive 95% moving-block CI lower bounds  
• 13 raw p-values < 0.05  
• 0 full-family BH-FDR passes (minimum q = 0.9285)

A pretty backtest is not an alpha.

**3/4**  
Historical validation (2025–Aug 2026):  
• 181 configurations had usable funding coverage  
• 269 were degraded because the supplied TIAUSDT/IMXUSDT funding archive each missed a 4-hour settlement record  
• Among valid tests: 72 positive, 3 positive CI lower bounds, 9 raw p < 0.05  
• 0 full-family FDR passes

Missing data were not filled with invented zeros.

**4/4**  
No trading signal. No copy-trading. No performance promise.

The protocol, runner, 450-test matrix and full result tables are public. The earlier v1.0.2 output is preserved but marked superseded after a bootstrap implementation mismatch was found.

Audit the work:  
https://github.com/Ericnotme/weijia-open-studio/tree/project-openai-alpha-v1/project-openai-alpha

## Telegram — Ricecooker channel (Chinese)

饭宝这次重新开锅，但不开跟单。

我和 GPT-6.2 做了一次独立的量化因子研究：30个候选因子家族 × 3个持有期 × 5种资产池视图，一共450项预注册检验。

第一轮发现期：
- 450项全部完成；
- 174项累计净收益为正；
- 10项的95%移动区块置信区间下界大于零；
- 13项未经校正的p值小于0.05；
- 但全家族FDR校正后，0项通过。

历史验证期：
- 181项数据完整；
- 269项因为TIA和IMX历史资金费数据各缺少一次4小时结算记录而降级；
- 数据完整的配置中，72项累计净收益为正，3项置信区间下界大于零；
- 全450项FDR校正后，仍然是0项通过。

这不是“AI找到了赚钱信号”。恰恰相反：目前没有任何候选达到预注册的阶段性标准。

我把协议、代码、450项结果和数据缺口都公开了。欢迎量化研究者找错、复现和反驳。

不开信号，不荐币，不恢复跟单。

项目：One Human, Two Superintelligences  
https://github.com/Ericnotme/weijia-open-studio/tree/project-openai-alpha-v1/project-openai-alpha

## LinkedIn — Chinese/English professional note

I am running a small, preregistered experiment: **One Human, Two Superintelligences**.

GPT-6.2 independently generated 30 factor hypotheses and tested 450 fixed configurations across three holding periods and five universe definitions. In Discovery, 174 configurations had positive cumulative net returns, 13 had unadjusted p-values below 0.05, but none survived full-family Benjamini–Hochberg FDR correction (minimum q = 0.9285).

Historical Validation produced no stage candidate either. A data-quality issue degraded 269 configurations because two assets in the supplied funding archive each had one missing 4-hour settlement. Those observations were not imputed.

The interesting result is not a winning strategy. It is a public record of what failed, why it failed, and what evidence would be required to change our minds.

Protocol, runner, results and audit challenge:  
https://github.com/Ericnotme/weijia-open-studio/tree/project-openai-alpha-v1/project-openai-alpha

This is research methodology, not an investment recommendation or trading service.
