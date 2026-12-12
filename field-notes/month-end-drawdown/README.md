# 两个月末都是 100，月中最多亏过多少？

鲜唯佳 · WEIJIA LAB · 2026-12-06

假设两份月报都只给你两个净值。月初 100，月末还是 100。现在要从两份策略里选一份，你能从这两个数判断哪个过程更平稳吗？

| 虚构账户 | 月初 | 月中 | 月末 | 月度收益 | 按这三次观测算出的最大回撤 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 100 | 100 | 100 | 0% | 0% |
| B | 100 | 80 | 100 | 0% | 20% |

用手指盖住「月中」一列，两条曲线的起点和终点就完全一样。B 从 80 回到 100，需要涨 25%。如果你在月中用钱，你面对的正是月报省掉的那个数。

## 自己算一遍

在[最大回撤与回本涨幅计算器](https://weijia-lab.com/tools/drawdown/?utm_source=github&utm_medium=referral&utm_campaign=lab_entry&utm_content=drawdown)（[English](https://weijia-lab.com/tools/drawdown/en/?utm_source=github&utm_medium=referral&utm_campaign=lab_entry&utm_content=drawdown_en)）里输入 `100 80 100`，再删掉中间的 `80`，看看最大回撤从多少变成了多少。

最大回撤衡量从此前高点到后来低点的最大跌幅。以下例子假设净值为正，中间没有出入金。用 Python 3 直接运行即可。

```python
def max_drawdown(values):
    peak = values[0]
    worst = 0.0
    for value in values:
        peak = max(peak, value)
        worst = max(worst, 1 - value / peak)
    return worst

for name, values in {"A": [100, 100, 100], "B": [100, 80, 100]}.items():
    month_end = [values[0], values[-1]]
    print(f"{name}: 三次观测 {max_drawdown(values):.0%}，只看月初月末 {max_drawdown(month_end):.0%}")
```

把 80 改成 60，再运行一次。你会读到 40% 和 0%。这组数字是我为说明问题构造的，不能据此推算任何实际账户的日内低点。即使拿到日末净值，日内路径仍然可能缺失。

## 拿去核对一张真的收益图

问出这句话就够开始了：「这条最大回撤是用哪一种频率的、已经处理过出入金的净值序列算出来的？」另外记下费用怎么扣、比较基准是什么。作者只提供月度数据时，可以准确地写「按月末净值估算」。

[读者指南里的收益实验](https://weijia-lab.com/blog/reader-guide/#returns) · [原文《赚了多少，先把怎么算说清楚》](https://weijia-lab.com/blog/returns-and-evidence/) · [另一项有数据与方法的复核：假设数据晚到三天](https://github.com/Ericnotme/weijia-open-studio/blob/main/ricecooker-open-kitchen/articles/three-day-delay/README.md)
