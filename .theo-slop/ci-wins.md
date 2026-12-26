# CI execution time

The sole workflow, .github/workflows/ci.yml, has one Ubuntu job with PR cancellation by ref and a 15 minute timeout. Checkout v7.0.1 and setup-python v7.1.0 use release tags matching actions.lock. Graphviz comes from apt and Poetry 2.5.3 from pipx. No explicit dependency cache is configured. Cache savings are unmeasured. There is one build, no forced single job setting, no Nix or Cargo step and no explicit tool compilation.

## One measured opportunity

With the project environment active, calling its interpreter directly for lint and test saves a median **0.900851144 seconds** per pair of targets in this Cloud VM. A uses two Poetry launches. B uses the Makefile override. All ten invocations exit 0. Times include process startup and exclude installation, build and queue time.

| Pair | A (ns) | B (ns) |
| --- | ---: | ---: |
| 1 | 3218598189 | 867471415 |
| 2 | 1496450754 | 773368211 |
| 3 | 1514555399 | 613704255 |
| 4 | 1708218696 | 702879205 |
| 5 | 1495644978 | 686442697 |

CI could set POETRY_VIRTUALENVS_IN_PROJECT=true for installation in a fresh checkout and pass PYTHON=.venv/bin/python to both targets. Verify the path and timing on the Python 3.14 runner before adoption. This measurement uses CPython 3.12.14 and flake8 7.5.0. No workflow or lock edits.

```sh
export PATH=/tmp/poetry26912/bin:$PATH
source /tmp/ergen26912/bin/activate
python - <<'PY'
import subprocess, time
for i in range(5):
    for args in [[], ['PYTHON=python']]:
        start = time.perf_counter_ns()
        subprocess.run(['make','lint','test',*args],check=True,stdout=subprocess.PIPE)
        print(time.perf_counter_ns()-start,flush=True)
PY
```
