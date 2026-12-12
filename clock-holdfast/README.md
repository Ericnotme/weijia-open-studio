# Clock · 三年锁 / Holdfast

**即使有私钥，今天也不能把三年后的钱花掉。** 这是一款用 Bitcoin Core 验证实际花费条件的开源实验钱包，附带离线现金流演练与历史回放。一个地址对应一份承诺，持有者自己保管密钥。

> **仅限无价值测试币。** 命令行只接受隔离回归测试链 regtest 和公共测试链 Signet。没有比特币主网模式。未通过独立安全审计。任何时候都不要输入或导入真实助记词、私钥或钱包。

**[第一次用？先看中文新手指南](QUICKSTART.zh-CN.md)** · 打开离线演练页、核对现金缺口、用本机测试币验证取回。

[三笔测试币的实际验收记录](REGTEST.md) · [威胁与恢复边界](SECURITY.md) · [历史样本](research/README.md) · [早期 Clock 项目](../clock-lock/)

## 先试最重要的两个问题

**第一，三年内会不会因为缺现金而不得不卖？** 直接用浏览器打开本目录的 `index.html`。它只在本地计算，不读取节点、钱包和行情，也不会保存输入。以合成数据为例，10 万元里锁住 5 万元，每月还缺 1,200 元，第 12 个月另支出 1 万元，第 34 个月会第一次缺现金。币价无论涨跌，都补不上锁外的缺口。勾选同伴模式可以再看多等 90 天的后果。

**第二，删掉应用或换个钱包，能否抢先取出？** 在本机安装 [Bitcoin Core](https://bitcoincore.org/en/download/) 并核验下载，将 `bitcoind` 与 `bitcoin-cli` 放入 PATH。已验版本为 31.3，Python 3.12，Linux x86-64。Python 程序只用标准库，需 3.10 或以上。

```sh
git clone --depth 1 https://github.com/Ericnotme/weijia-open-studio.git
cd weijia-open-studio/clock-holdfast
python3 demo.py
```

实验创建无外连的临时节点，开采并锁住三笔测试币。它重载持有人备份、扫描输出、尝试提前花费，再推进本地测试链时间，真正把符合规则的交易打包进区块。最后核对余额，正常退出时销毁临时目录。无需联网同步、申请测试币或等待三年。测试链可以调时间，公开链上的用户无法用改手机日期的方式跳过共识规则。

## 两种约定

A 为持有人，B 为可选同伴。T 为建单时刻的 UTC 日历三周年，2 月 29 日到期的目标年没有对应日期时顺延到 3 月 1 日。下表按链尖最近 11 个区块的时间中位数 MTP 判断下一块的花费资格。

| 条件 | 自己锁 | 同伴共签 |
|---|---|---|
| MTP ≤ T | 不可花费 | 不可花费 |
| T < MTP ≤ T + 90 天 | A | A 和 B |
| MTP > T + 90 天 | A | A，B 不再必需 |

即使两人同意也不能提前解除。B 无法单独转走资产，失联最多延长约 90 天的签名限制。A 始终必需，丢失 A 的密钥及备份会永久失去访问权。到期后只是可以签名花费，不会自动交易。共签约束的是有效签名，双方仍可提前签好未来交易，无法保证人在到期时再做一次决定。

**这是绝对日期锁。** 地址创建时确定 T，资金确认后脚本才实际约束该输出。延迟存入会缩短实际等待时间。每次实验新建单独的收据，旧地址到期后不得再次使用。只约束发往这个地址的币，交易所余额、普通钱包余额、借款、其他账户和衍生品交易都不受限制。

## 脚本与恢复

代码用 Bitcoin Core 构建原生隔离见证脚本 P2WSH。锁在未花费交易输出的花费条件里。持有人单独签一笔更早的交易也绕不过 `OP_CHECKLOCKTIMEVERIFY`。下面用字母表示公钥和时间戳，实际收据包含完整带校验和的输出描述符。

```text
wsh(and_v(v:pk(A),after(T)))
wsh(and_v(v:pk(A),and_v(v:after(T),or_d(pk(B),after(U)))))
```

U 为 T 后 90 天。第一段交易的 nLockTime 取 T，独自取回时取 U。输入的 nSequence 设为 0xfffffffd。相对时间锁的时间字段只有 16 位、单位为 512 秒，单次不足三年，因此使用绝对锁。

- [BIP 65](https://bips.dev/65/) 和 [BIP 113](https://bips.dev/113/) 说明脚本条件与链上时钟。[BIP 68](https://bips.dev/68/) 描述相对时间的范围。
- [BIP 379](https://bips.dev/379/) 定义 Miniscript 组合。[BIP 380](https://bips.dev/380/) 描述输出描述符。[BIP 174](https://bips.dev/174/) 定义部分签名交易 PSBT。
- 保留独立的 Core 签名钱包备份、Holdfast 收据与入金交易标识。单独的收据不含私钥，单独的普通钱包恢复也不会自动发现这些自定义脚本。用备份恢复原始签名钱包后以收据执行 `verify` 和 `scan`。本项目验证的是 Core 钱包备份恢复，未验证跨厂商助记词恢复。

## 用自己的测试节点演练

优先运行上面的 `demo.py`。以下路径供已经同步 Signet、准备了专用测试钱包的开发者手工操作。**本次只验证了隔离 regtest 的全流程，未在公共 Signet 上端到端转账。** 只使用无价值测试币，全程核对当前节点和公钥。

1. 在本地 Signet 节点加载专用 Bitcoin Core 描述符钱包，例如 `alice`。如有同伴，请对方在独立测试钱包运行 `python3 holdfast.py --chain signet --wallet bob key`，通过可信渠道核对返回的压缩公钥。不要收集对方的私钥。
2. 先用 `--practice` 缩短实验。首次到期为一小时后，同伴窗口也缩为一小时。省略此参数才是三周年模式。对同伴模式，在 `new` 命令末尾增加 `--peer` 与对方公钥。

```sh
python3 holdfast.py --chain signet --wallet alice new rehearsal.json --practice
python3 holdfast.py --chain signet --wallet alice verify rehearsal.json
```

3. 在另一份可信环境复核网络、T、U、公钥、描述符、派生地址与收据指纹。为签名钱包做备份，把收据和指纹分开保存。只有在首次截止时间尚未逼近且有足够确认时间时，才用独立测试钱包将少量 Signet 测试币发往收据地址。此程序不会代为入金。
4. 确认后扫描未花费输出。扫描读取整个 UTXO 集，可能耗时。记下返回的 `outpoint`。到期后用实际值替换下方 `TXID:VOUT`。费用以聪为单位，示例 500 聪仅用于演练。

```sh
python3 holdfast.py --chain signet --wallet alice scan rehearsal.json
python3 holdfast.py --chain signet --wallet alice draft rehearsal.json TXID:VOUT --fee-sats 500 --out return.b64
```

5. 结果是一份未签名的 Base64 PSBT，仅有一个输入和一个由同一持有人钱包新生成的找回地址。用 Bitcoin Core 的 `decodepsbt` 核对金额、输出、费用和锁定时间。用持有人测试钱包的 `walletprocesspsbt` 签名。共签期由同伴先独立验证，再对前一步的 PSBT 追加签名。用 `finalizepsbt` 和 `testmempoolaccept` 核验完成状态。普通命令行不会自动签名或广播。完整的签名、广播和确认实验只在 `demo.py` 的私有 regtest 中执行。

## 复核与打包

```sh
python3 -m unittest -v
HOLDFAST_CORE_TEST=1 python3 -m unittest -v test_cli
python3 -m unittest discover -s research -v
python3 research/replay.py --check
python3 pack.py
```

默认跳过依赖 Core 的命令行集成测试。历史复算使用公开接口，见[数据方法](research/README.md)。最后一条命令生成不覆盖已有文件的单文件演练页 `Clock-Holdfast.html`。网页不含签名器，不显示收款地址。

[MIT](LICENSE) 仅许可原创代码。行情和情绪数据的权利归原提供方，引用须保留原始来源。任何历史结果都不能证明强制持有能带来超额收益。
