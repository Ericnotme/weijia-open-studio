# 带着一个问题来，挑一件作品试试

鲜唯佳 · Weijia Xian ｜ [WEIJIA LAB](https://weijia-lab.com/) ｜ [在官网阅读](https://weijia-lab.com/experiments/field-guide/) ｜ 2026-12-06

鲜唯佳的八件可动手体验的作品。两人合解棋谜、八分钟听辨摇摆节奏、用反例检查 AI 回答，或复算月报里看不见的回撤。

*Eight hands-on projects in chess, listening, decision-making and evidence. Each question leads to an original work you can try.*

## 两个人只有一块屏幕，有什么能合作解的棋谜？

*Can two people solve a chess puzzle together on one screen?*

**弈合**　同一盘棋，两人各看一条线索。五道合作谜题里，最有意思的一步往往是听对方解释。

打开第一题。各自看完线索，轮流说出一个能排除的可能，再商量答案。

[解第一道棋谜](https://weijia-lab.com/works/yihe-twoviews-1026/)

## 棋子明明有人保护，为什么我吃不回来？

*When can a defended chess piece still be lost?*

**弈外 · 破招**　一句棋谚可能漏了前提。在「破招」里，把“有保护就能吃回”当成待检验的规则，亲手找反例。

先指出打算回吃的棋子，再走一遍变化。找出哪一步让原计划失效。

[上棋盘试一次](https://knight-room.weijiaxian.chatgpt.site/refute.html)

## 我能听出爵士乐里的摇摆节奏吗？

*Can I hear swing timing? Is there a blind listening exercise?*

**Swing 节奏盲测**　戴上耳机，留八分钟。先做 10 道前测，再做 8 道练习和 10 道后测。同一个人可以比较自己两轮的表现。

第一轮先凭耳朵选。结束后记下前后各答对几道，再回想哪一种节奏最容易听混。单次成绩只描述这一次练习。

[开始听辨](https://weijia-lab.com/research/swing-blind-test/)

## AI 说手机上的问题修好了，我该追问什么？

*How do I check an AI claim that a mobile bug is fixed?*

**再问一次 · AI 纠错题集**　桌面端导出成功三次，手机端的原始报错还需要单独验证。这个合成案例和另外九道题都有可对照的判定条件。

打开 E09，只把题面给模型。回答后再展开标准，看它有没有说清楚在哪台设备测过、哪段操作还需要重做。

[打开题集](https://weijia-lab.com/blog/ai-correction-probes/)

## 月初和月末都是 100，最多可能亏过多少？

*Can a flat monthly return hide a 20% drawdown?*

**月末净值与回撤 · Python 实验**　只知道首尾就无法还原途中的低点。假设没有出入金，100 → 80 → 100 的期末收益是 0%，三次观测中最大回撤为 20%。从 80 回到 100 要涨 25%。

把示例里的 80 改成 60。先猜两个结果，再运行代码比较三次观测和只看首尾的差异。

[查看数据与代码](https://github.com/Ericnotme/weijia-open-studio/tree/main/field-notes/month-end-drawdown) · [原始资料](https://weijia-lab.com/blog/returns-and-evidence/)

## 如果十二个选择只准重选一次，我会改哪一个？

*Which of twelve choices would I change if I could redo just one?*

**人生退换处**　这个短篇互动作品给你十二次选择，然后让你重选一次。和朋友玩完同一轮，比较各自把重选机会留给了哪里。

按直觉走完。重选前写下你打算挽回什么，重选后看故事有没有给你预期的东西。

[走完十二个选择](https://weijia-lab.com/games/life-exchange/)

## 怎样把两个不相干的念头变成一个值得问的问题？

*How can I turn two unrelated ideas into a question?*

**回声地图**　把两张想法卡配在一起，写出一个能继续追问的问题。笔记保存在当前浏览器，可以导出。

比如把「候诊室」和「爵士合奏」放在一起。两种场景里，人靠什么信号听出该轮到自己了？再换成你今天遇到的两件事。

[配两张卡](https://weijia-lab.com/echo-map/)

## 怎样把一个投资观点写成日后能核查的假设？

*How can I make an investment thesis testable?*

**见潮 · Jianchao**　用合成示例检查一个判断依赖的证据、成本和时间窗。公开源码和验证记录可以逐项核对。

挑一个有截止日期的预测，先写明哪项观测会推翻它。再到项目的验证记录里，看工程检查实际覆盖了什么。

[体验合成演示](https://strategy-lab.weijiaxian.chatgpt.site/) · [原始资料](https://github.com/Ericnotme/fanshi-research/blob/main/docs/validation.md)

---

[浏览博客](https://weijia-lab.com/blog/) · [按问题读文章](https://weijia-lab.com/blog/reader-guide/) · [查看公开源码](https://github.com/Ericnotme/weijia-open-studio/) · [作品数据（JSON）](work-index.json)
