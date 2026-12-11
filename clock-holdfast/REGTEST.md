# 隔离验证记录

2026-12-11 UTC，Linux x86-64，Python 3.12，Bitcoin Core 31.3。官方发行包校验和已复核。下面是一次本地运行的原始标准输出。每次运行都创建新密钥与不同的绝对时点，请以本机复现结果为准。

执行 `python3 demo.py`。本地节点无外连，创建新钱包、开采测试币、调用真实脚本验证并在本地确认花费。MTP 由模拟时间和新挖区块推进。未接入公共 Signet 或主网。

```text
/Satoshi:31.3.0/  ·  regtest  ·  0 peers
T = 2029-12-11T14:00:21Z  |  T + 90 days = 2030-03-11T14:00:21Z
✓ Restored owner backup + receipts rediscovered all three confirmed outputs
✓ Coordinator stopped: Receipt differs
✓ Coordinator stopped: Owner key missing
✓ Coordinator stopped: Not mature
✓ Early valid owner spend rejected by Core (non-final)
✓ Fresh owner signature with nLockTime=0 fails the output script (CLTV)
✓ Exactly MTP = T is still too early
✓ Identical signed transaction is accepted at MTP = T + 1
✓ Coordinator stopped: Wrong funding script
✓ Coordinator stopped: Fee must
✓ Joint window: neither signer finalizes alone
✓ Joint window: owner + peer accepted
✓ Solo fallback cannot be mined during joint window
✓ Fallback boundary is strict too
✓ Peer alone still cannot finalize after the fallback date
✓ Owner alone recovers after 90 days
✓ All three outputs spent and confirmed back to owner, less 3 × 500 sat
PASS · temporary regtest destroyed · no live funds
```

核心区分在于两条失败记录。`non-final` 表示交易自身尚未到可确认时间。另一次实验让同一持有人重新签署 nLockTime 为零的交易，重建见证后仍触发脚本的锁定时间错误。这一条直接检查了输出脚本。

测试共 10 项规则单测、1 项 CLI 集成与 3 项研究边界测试。浏览器核对了多文件和单文件版本，在 320、390、810、1,024 和 1,170 像素视口检查七轮切换、输入边界和重置。所有验证都不能替代正式安全审计。
