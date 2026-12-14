# F09 Eraser · Can you erase a backtest lead?

**[Play in English ↗](https://rawcdn.githack.com/Ericnotme/weijia-open-studio/d56c3c78d78a50403bd84592d95bed9720c762ed/viral-lab/campaigns/2026-12-f09-eraser/index.html#en) · [中文试玩 ↗](https://rawcdn.githack.com/Ericnotme/weijia-open-studio/d56c3c78d78a50403bd84592d95bed9720c762ed/viral-lab/campaigns/2026-12-f09-eraser/index.html#zh) · [Discuss your result on GitHub](https://github.com/Ericnotme/weijia-open-studio/issues/10)**

Weijia Xian · Weijia Lab · 14 December 2026 · [中文题面](#中文版)

A crypto perpetuals backtest led its volume-only benchmark by **15.11 percentage points** across 42 fortnights. You are the skeptical reviewer. You get to see all the results **before** you delete two periods from both series.

**Can you erase at least half the lead? Can you erase all of it?** Make a guess. Then try again with one restriction. Your two dates must be adjacent.

| Round | Permitted deletions | Pairs to check |
| --- | --- | ---: |
| 1 | Any two fortnights | 861 |
| 2 | One uninterrupted 28-day window | 41 |

The browser version runs locally without a login. If the player is unavailable, [download the standalone HTML](https://raw.githubusercontent.com/Ericnotme/weijia-open-studio/d56c3c78d78a50403bd84592d95bed9720c762ed/viral-lab/campaigns/2026-12-f09-eraser/index.html) and open it in a browser. You can also [inspect the CSV](history.csv) here.

<details>
<summary>Hint for the reviewer</summary>

Filter to rows where `segment` equals `test`. Subtract `volume_oos_net_bp` from `separate_net_bp` in each row. Divide by 100 for percentage points. Can you solve round one without enumerating the pairs? What changes when you have to use neighbors?

</details>

<details>
<summary>Answer key · includes the single-block extension</summary>

| Rule | UTC start dates | Share of original lead removed | Lead left |
| --- | --- | ---: | ---: |
| Best unrestricted pair | 2025-11-04 and 2026-03-24 | 61.28% | 5.8516589 pp |
| Best adjacent pair | 2025-11-04 and 2025-11-18 | 36.08% | 9.6600774 pp |

Only one unrestricted pair removes half or more. No pair erases everything. For a fixed sum, choosing the two largest paired gaps is optimal. For adjacent dates, scan all 41 overlapping two-period sums. The count of qualifying pairs is descriptive. There is no randomization model here from which to infer a p-value.

**One more twist.** If you erase one uninterrupted block, six periods suffice to halve the cumulative gap. It takes eight to halve the **average** gap of the retained periods, since the denominator shrinks. With either measure, the shortest block that flips the sign is 24 periods. These are retrospective thresholds on one sample.

</details>

### Reproduce both rounds

Put [history.csv](history.csv), [check.py](check.py) and [blocks.py](blocks.py) in the same folder. Python 3.9+, standard library only, no API keys or data subscription. Both commands verify the frozen CSV checksum and run offline.

```sh
python3 check.py history.csv
python3 blocks.py
```

**What is being tested?** Concentration of an observed performance gap. F09 uses open interest and volume. Its benchmark uses volume alone. The paired test segment runs from 14 January 2025 to 25 August 2026 UTC. It uses separately settled net returns on fixed initial capital. The underlying historical window was reused in research. Deleting rows neither replays trading nor identifies the effect of open interest. Historical simulation only. [Source and limitations](https://weijia-lab.com/research/f09/#audit).

If you were testing dependence on one market episode, what would you delete? [Propose a test or report a discrepancy in issue #10](https://github.com/Ericnotme/weijia-open-studio/issues/10). A one-line rule is enough. No personal portfolio data needed.

---

## 中文版

**[任意两期与连续两期，直接试玩](https://rawcdn.githack.com/Ericnotme/weijia-open-studio/d56c3c78d78a50403bd84592d95bed9720c762ed/viral-lab/campaigns/2026-12-f09-eraser/index.html#zh) · [提交复算或新规则](https://github.com/Ericnotme/weijia-open-studio/issues/10)**

### 假如给你一块橡皮，能擦掉我的回测优势吗？

**你是这份回测的审稿人。给你两次删除机会。**

F09 把成交量和未平仓量放在一起。对照组只看成交量。原样本外有 42 个双周，F09 的累计净收益领先对照组 **15.11 个百分点**。

从两条记录里同时划掉相同的两个双周。你可以先偷看全部数据，再挑最狠的两刀。

| 先投一票 | 你最多能擦掉多少领先幅度？ |
| --- | --- |
| A | 不到一半 |
| B | 至少一半，但还剩一点 |
| C | 全部，甚至反超 |

[翻开 42 期所在的原始表](history.csv)　·　[回到官网切换两条曲线](https://weijia-lab.com/research/f09/?utm_source=github&utm_medium=referral&utm_campaign=f09_eraser#history)

<details>
<summary>需要一点提示？</summary>

只看 segment 等于 test 的行。每行用 separate_net_bp 减去 volume_oos_net_bp。最大两项就是你要的两刀。两列都是基点，除以 100 得到百分点。

</details>

<details>
<summary>揭晓答案，看看是哪两个双周</summary>

**B。** 861 种删法里，恰好一种能擦掉超过一半的领先幅度。没有任何一对能让领先归零。

| 双周起始日（UTC） | F09 比对照多出的收益 |
| --- | ---: |
| 2025-11-04 | 5.1784 个百分点 |
| 2026-03-24 | 4.0817 个百分点 |

两期合计贡献了原领先幅度的 **61.28%**。删去两期还剩 **5.85 个百分点**。原始累计值为 42.810842% 与 27.699142%，先按原始精度相减，再四舍五入。

加一道题。如果允许继续删，最快到第几刀才会翻转？

<details>
<summary>继续揭晓</summary>

按贡献从大到小删去五期，还领先约 0.42 个百分点。第六期删完，落后约 1.13 个百分点。

</details>
</details>

### 用一条命令查我的算术

下载 [check.py](check.py) 和 [history.csv](history.csv) 到同一目录，使用 Python 3.9 或更新版本，无需第三方软件包。

```sh
python3 check.py history.csv
```

程序先核对原表的 SHA-256，再枚举所有日期对。算出不同结果，欢迎把你选的两个日期和差额告诉我，方便逐期核对。无需上传自己的交易记录。

### 这道题能说明什么

这里检验的是**历史领先幅度集中在哪几期**。使用官网原样本外分段独立结算口径，双周净收益相对初始本金相加。只删除已有记录，未重新模拟跳过交易后的成本与持仓。日期是事后挑选的，861 是组合数，不能用来估计未来获胜概率。

**加赛**　如果只准删除一个连续区间，累计差额减半、剩余各期平均差额减半，分别最少要删几期？把 [blocks.py](blocks.py) 放进同一目录，运行 `python3 blocks.py` 可查看两种口径的结果。[告诉我你会怎么检验](https://github.com/Ericnotme/weijia-open-studio/issues/10)。

这段历史曾用于筛选。两组差额不能全归因于未平仓量，也不能证明有独立预测力。全部数字来自历史模拟，仅供研究复核。

[核对公开原表](https://weijia-lab.com/research/f09/history.csv)　·　[查看归因和局限](https://weijia-lab.com/research/f09/#audit)　·　[再审一份没有通过评级的研究](https://weijia-lab.com/negative-results/?utm_source=github&utm_medium=referral&utm_campaign=f09_eraser#N18)

鲜唯佳 · 唯佳 Lab · 2026-12-14　[公开实验记录](../2026-12-field-tests.md)
