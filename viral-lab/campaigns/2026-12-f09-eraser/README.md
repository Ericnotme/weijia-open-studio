# 假如给你一块橡皮，能擦掉我的回测优势吗？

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

## 用一条命令查我的算术

下载 [check.py](check.py) 和 [history.csv](history.csv) 到同一目录，使用 Python 3.9 或更新版本，无需第三方软件包。

```sh
python3 check.py history.csv
```

程序先核对原表的 SHA-256，再枚举所有日期对。算出不同结果，欢迎把你选的两个日期和差额告诉我，方便逐期核对。无需上传自己的交易记录。

## 这道题能说明什么

这里检验的是**历史领先幅度集中在哪几期**。使用官网原样本外分段独立结算口径，双周净收益相对初始本金相加。只删除已有记录，未重新模拟跳过交易后的成本与持仓。日期是事后挑选的，861 是组合数，不能用来估计未来获胜概率。

这段历史曾用于筛选。两组差额不能全归因于未平仓量，也不能证明有独立预测力。全部数字来自历史模拟，仅供研究复核。

[核对公开原表](https://weijia-lab.com/research/f09/history.csv)　·　[查看归因和局限](https://weijia-lab.com/research/f09/#audit)　·　[再审一份没有通过评级的研究](https://weijia-lab.com/negative-results/?utm_source=github&utm_medium=referral&utm_campaign=f09_eraser#N18)

鲜唯佳 · 唯佳 Lab · 2026-12-14　[公开实验记录](../2026-12-field-tests.md)
