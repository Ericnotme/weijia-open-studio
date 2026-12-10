# Negative-result meta-learning (experimental)

This additive module studies research allocation, not asset returns or real-money strategy deployment. It learns from published historical failures and asks whether a fixed small next-round evaluation budget can be allocated more efficiently than a discovery-Sharpe rule.

- [Protocol](PROTOCOL.md): data contract, evaluation, limitations and next-stage test.
- [Reproducible evaluator](negative_meta.py)
- [Results](results.json): deterministic output on canonical published ledgers.
- [Interpretation](REPORT_CN.md): Chinese research notes.

Run from the project root with Python 3 and NumPy:

```sh
python negative-meta/negative_meta.py --self-test --root . --out /tmp/negative-meta-results.json
```

Verify the source ledgers against the included hashes. The code reads only frozen historical CSVs already in this repository. Do not import sealed holdout, live/shadow outcomes, private signals, credentials or raw exchange archives. No results here modify any historical gate, active shadow arm, Round 4a experiment or existing automation.

**Use restriction:** not a signal, portfolio, candidate promotion or trading recommendation. The underlying archive is crypto perpetuals, not A-share data. Even a better historical research ranking is not proof of actual discovery efficiency on future observations.

The reference run used Python 3.13-compatible code and the exact NumPy version recorded in results.json. `results.json` includes SHA-256 of all seven input CSVs, so reproductions can compare them and the output digest. The local validation reran the self-test and evaluator twice and compared outputs byte-for-byte; an independent reviewer reproduced the same JSON. This is a reproduction of published derived ledgers, not independent reconstruction from raw market data.
