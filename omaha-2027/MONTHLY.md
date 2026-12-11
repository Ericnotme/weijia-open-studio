# 公开账本的追加与复算

所有月份均在 project-omaha-2027 分支的 omaha-2027 目录内维护。以 [预注册规则](PROTOCOL.md) 和首次公开的 lock.json 为准。任何人均可离线复算，无需买入证券。

1. 核验首个公开提交中的锁定摘要、引擎及计分逻辑。运行下列命令生成下一期的空白模板。不要把空模板、合成样本或手工假设写入正式记录。
2. 按模板内 14 个链接逐项核对 Stock Analysis 日线表中的代码、美国日期及表头。建仓期 00 按起始日的 Close 建档。第 01 至 12 期在每只证券的同一张表中找到两个指定交易日，填入各自的 Adj. Close。数字使用页面显示精度，去除千位分隔符。核对无误才将 checked 改为 true，记录实际 UTC 采集日期。不同证券无需在同一秒读取。
3. 缺失或异常先停止，保留上一期完整成绩。将缺少的标的、日期、原因和查询链接写在独立的状态说明里，不能用猜测填补。恢复后按顺序补齐，不能跳过未记录月份。00 期只有费用，最终一期结束前禁止给出全年通过结论。
4. 执行追加与复核命令。记录使用新文件，意外中断时运行 report 和 build.py 恢复衍生报表，不要删除或重造旧文件。提交新增的 records/NN.json、series.json、SCOREBOARD.md、Omaha-2027.html 和必要的状态说明。外部页面可能修订、延迟或限制历史覆盖，引用链接与抄录数字不构成第三方认证。

生成模板前运行

```sh
python engine.py verify
python ledger.py check
python ledger.py next > snapshot.local.json
```

填好真实数据后运行

```sh
python ledger.py record snapshot.local.json
python ledger.py check
python -B -m unittest -v
python build.py
```

发布前核对 git diff 仅含新记录及衍生文件。每份记录连接前一份摘要，首份连接锁定文件。records/12.json 为最终一期，之后不要继续追加。旧版两资产实验只接受伯克希尔年报数据，见 legacy/PROTOCOL.md。
