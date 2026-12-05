"""Compare two ways of summing weekly blocks in the archived Batch 02 and 03 evaluators."""
import argparse
from contextlib import redirect_stdout
import importlib
import io
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from unittest.mock import patch

from replay_mac_campaigns import protect_inputs


def sequential_sum(values, start=0):
    for value in values:
        start += value
    return start


def differences(left, right, path=()):
    if isinstance(left, dict) and isinstance(right, dict) and left.keys() == right.keys():
        for key in left:
            yield from differences(left[key], right[key], path + (key,))
    elif isinstance(left, list) and isinstance(right, list) and len(left) == len(right):
        for index, (a, b) in enumerate(zip(left, right)):
            yield from differences(a, b, path + (index,))
    elif left != right:
        yield path


def replay(source, scratch):
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(source), str(source / 'evaluator/fanbao_audit_scaffold')]
    protect_inputs(scratch)
    evaluator = importlib.import_module('src.evaluator_b3')
    result = []
    for batch in ('batch_02', 'batch_03'):
        module = importlib.import_module('src.run_' + batch)
        ledger = Path('reports') / (batch + '_ledger.json')
        expected = json.loads((source / ledger).read_bytes())
        expected.pop('meta', None)
        for method, implementation in [('builtin', sum), ('sequential', sequential_sum)]:
            with patch.object(evaluator, 'sum', implementation, create=True), redirect_stdout(io.StringIO()):
                getattr(module, 'run_' + batch)(scratch)
            observed = json.loads((scratch / ledger).read_bytes())
            observed.pop('meta', None)
            delta = list(differences(expected, observed))
            ci = sum('ci95_bp' in path for path in delta)
            reasons = sum('final_verdict_reasons' in path for path in delta)
            result.append(dict(batch=batch, method=method, ci_endpoints=ci,
                               reason_strings=reasons, other=len(delta) - ci - reasons))
    print(json.dumps(result, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive_directory', type=Path)
    source = parser.parse_args().archive_directory.resolve()
    with tempfile.TemporaryDirectory(prefix='ricecooker-rounding-') as directory:
        scratch = Path(directory).resolve()
        for split in ('explore', 'val'):
            shutil.copytree(source / 'data' / split, scratch / 'data' / split)
        (scratch / 'reports').mkdir()
        child = os.fork()
        if child == 0:
            try:
                replay(source, scratch)
            except Exception as exc:
                print(type(exc).__name__, str(exc), file=sys.stderr, flush=True)
                os._exit(1)
            os._exit(0)
        _, status = os.waitpid(child, 0)
        raise SystemExit(os.waitstatus_to_exitcode(status))


if __name__ == '__main__':
    main()
