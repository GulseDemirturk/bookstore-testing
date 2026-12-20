"""Controlled mutation experiment.

Applies ONE mutant at a time to the corrected implementation, runs a test
suite, records the outcome, and restores the original file before the next
mutant. Usage (from the repository root):

    python mutation/run_mutation.py --suite starter  tests/test_starter.py
    python mutation/run_mutation.py --suite expanded tests
    python mutation/run_mutation.py --suite expanded --mutants mutation/mutants_round2.json tests

Results are written to mutation/results_<suite>.csv and printed as a table.
"""
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIMEOUT_S = 60


def run_pytest(targets):
    """Run pytest once; return (outcome, killing tests, raw returncode)."""
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / 'r.xml'
        cmd = [sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider',
               f'--junitxml={report}', *targets]
        try:
            proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True,
                                  text=True, timeout=TIMEOUT_S)
        except subprocess.TimeoutExpired:
            return 'timeout', [], None
        if not report.exists():
            return 'error', [], proc.returncode
        failed = []
        for case in ET.parse(report).getroot().iter('testcase'):
            if case.find('failure') is not None or case.find('error') is not None:
                failed.append(f"{case.get('classname').split('.')[-1]}::{case.get('name')}")
        return proc.returncode, failed, proc.returncode


def clear_pycache():
    for d in ROOT.rglob('__pycache__'):
        shutil.rmtree(d, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--suite', required=True)
    ap.add_argument('--mutants', default='mutation/mutants.json')
    ap.add_argument('targets', nargs='+')
    args = ap.parse_args()
    mutants = json.loads((ROOT / args.mutants).read_text())

    clear_pycache()
    rc, failed, _ = run_pytest(args.targets)
    if rc != 0:
        sys.exit(f'Baseline is not green for suite {args.suite}: {failed}')

    rows = []
    for m in mutants:
        path = ROOT / m['file']
        original_text = path.read_text()
        lines = original_text.splitlines(keepends=True)
        idx = m['line'] - 1
        if lines[idx].count(m['original']) != 1:
            sys.exit(f"{m['id']}: original expression not found once on line {m['line']}")
        lines[idx] = lines[idx].replace(m['original'], m['mutant'])
        try:
            path.write_text(''.join(lines))
            clear_pycache()
            rc, failed, _ = run_pytest(args.targets)
        finally:
            path.write_text(original_text)      # restore baseline after every run
            clear_pycache()
        if rc == 'timeout':
            outcome = 'timeout'
        elif rc == 1 and failed:
            outcome = 'killed'
        elif rc == 0:
            outcome = 'survived'
        else:                                   # pytest exit 2-4: collection/import/usage error
            outcome = 'invalid'
        rows.append({**m, 'suite': args.suite, 'outcome': outcome,
                     'killed_by_count': len(failed) if outcome == 'killed' else 0,
                     'killed_by': '; '.join(failed) if outcome == 'killed' else ''})
        n_killing = len(failed) if outcome == 'killed' else 0
        print(f"{m['id']:4} {m['file']}:{m['line']:<3} {outcome:10} {n_killing:3} failing tests")

    tag = Path(args.mutants).stem.replace('mutants', '').strip('_')
    out = ROOT / 'mutation' / f"results_{args.suite}{'_' + tag if tag else ''}.csv"
    with out.open('w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f'Wrote {out}')


if __name__ == '__main__':
    main()
