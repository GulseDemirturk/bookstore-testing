# Online Bookstore testing project
Read the separate student project brief for the authoritative requirements and weekly tasks. Run commands from this directory using Python 3.12.

    python -m pip install -r requirements.txt
    python -m pytest -v
    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing

The supplied tests are only a starting point. Preserve the original implementation in Git before making changes. Do not treat the implementation as the specification.

## Final project: how to run (added by the team)

Python 3.12, from this directory:

    python -m pip install -r requirements.txt
    python -m pytest -v
    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml

`pytest.ini` limits the suite to `tests/` (82 tests).

| Path | Contents |
|---|---|
| `tests/test_starter.py` | Original starter tests (unchanged) |
| `tests/test_pricing.py` | REQ-P1..P4: partitions, boundaries, complete decision tables |
| `tests/test_orders.py` | REQ-O1..O4: inventory partitions/boundaries, state-transition table |
| `tests/conftest.py` | Fresh-object fixtures (`shop`, `snapshot`) |
| `mutation/` | Mutant definitions, runner script and CSV results |
| `flaky_demo/` | Order-dependent test demo (before/after) and 10-run script |
| `evidence/` | Terminal outputs and coverage reports used in the report |

Git history: commit `a0ffa91` is the untouched starter code; `14420c2` adds
the expanded suite before any fix; defects D1-D3 are fixed in three separate
commits after it (`c2fbf76`, `94c7c03`, `c9f2dab`). `2fa2667` is the
temporary CI fault and `ca6f9d2` reverts it.

Mutation experiment (restores the original file after every mutant):

    python mutation/run_mutation.py --suite starter tests/test_starter.py
    python mutation/run_mutation.py --suite expanded tests
    python mutation/run_mutation.py --suite coverage_only mutation/coverage_only_suite
    python mutation/run_mutation.py --suite starter --mutants mutation/mutants_round2.json tests/test_starter.py
    python mutation/run_mutation.py --suite expanded --mutants mutation/mutants_round2.json tests
    python mutation/run_mutation.py --suite coverage_only --mutants mutation/mutants_round2.json mutation/coverage_only_suite

Every mutant replaces exactly one operator or one constant (ROR, AOR,
Boolean or CRP); no mutant changes two tokens or inserts new code.

Flaky-test demo (10 runs before and after the repair):

    bash flaky_demo/run_flaky_demo.sh
