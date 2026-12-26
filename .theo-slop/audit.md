# Stage 1 review

All six source, template and test files listed in audit.json received full review. The three findings require independent verification before changes.

## S1. Public forwarding function

`ergen.main.main` forwards directly to `generate_erd` at main.py lines 40-41. The CLI calls the latter directly. The equality assertion in test_quoted_dot_and_escaped_html_labels checks compatibility between two imports and can fail if the wrapper changes. Preserve that public contract.

## S2. Repeated CLI argument

Lines 45, 55 and 63 of cli.py independently specify the same required path and stdin help for ping, er and validate. A shared Typer Annotated type could keep the help consistent. Check required argument handling and all three help screens before adoption.

## S3. A NUL in the title breaks DOT output

The YAML escape below decodes to a NUL. The string quoting function at main.py lines 13-17 passes it through to the graph label. Graphviz 2.42.4 reports a quoted string syntax error at line 7. A regression test should require a clear input error with empty stdout for unsupported characters.

```sh
PYTHONPATH=src /tmp/ergen26912/bin/python -B - <<'PY'
from typer.testing import CliRunner
from ergen.cli import app
import subprocess
r=CliRunner().invoke(app,['er','-'],input=r'{version: 1, title: "\0", tables: []}')
p=subprocess.run(['dot','-Tsvg'],input=r.stdout,text=True,capture_output=True)
print(r.exit_code,p.returncode,p.stderr)
assert r.exit_code==0 and p.returncode!=0
PY
```

## Checks with no findings

Every test checks an observable result. The Graphviz test has a subprocess deadline and no fixed sleep. No victim sleeps, redundant code comments or dead legacy paths were identified. The sentinel comment explains a default choice. The two schema passes allow forward references. Rendering unresolved references is documented behavior.
