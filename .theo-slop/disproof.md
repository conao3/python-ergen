# Stage 2 independent disproof

Reviewed commit 1ba4bc6ff81274f73f8a3e35c7061e845f13d66f.

One finding survived, two were disproved and none were vetoed.

## S1 (disproved) Public renderer entry point

The CLI calls generate_erd directly, but tests/test_render.py imports both names and calls main in test_quoted_dot_and_escaped_html_labels. Removing main breaks that import. An alias would lose its distinct function name and its lookup of generate_erd at call time. Keep both public functions in src/ergen/main.py:40-46.

## S2 (disproved) Required CLI arguments

The console script targets ergen.cli:app. Each declaration at src/ergen/cli.py:45,55,63 supplies metadata for a different command. For ping, er and validate, CliRunner returned 0 with the documented stdin help and 2 for a missing input_file. tests/test_cli.py checks UTF-8 file and stdin equivalence for all three. Moving metadata to Annotated would change the Python signatures without correcting any observed defect.

## S3 (survived) NUL in a graph title produces invalid DOT

Invoke er - with {version: 1, title: "\0", tables: []} via typer.testing.CliRunner. YAML decodes the escape and ErdType accepts it. The dot_string filter at src/ergen/main.py:13-17 leaves byte 0x00 in the label at erd.dot.jinja:7. er exited 0 but dot -Tsvg exited 1 with a quoted string syntax error on line 7. With either "ok" or "\\0" as the title, both exited 0. The punctuation fixture has no NUL. A regression check should require er to exit 1 with a contextual stderr message and empty stdout for the decoded NUL. Preserve literal backslashes, existing public signatures and partial diagrams.

## Verification and separate performance leads

All 32 tests passed with CPython 3.12.14, locked dependencies and Graphviz 2.42.4, including the SVG integration test. No fixed sleeps or cancellation victims were present. Keep the 10 second subprocess deadline.

10wh.md is a separate benchmark lead. PyYAML 6.0.5 SafeLoader rejected a plain title containing a tab (title: a<TAB>b), while CSafeLoader accepted it. Both also gave different diagnostics for an unclosed flow list. The reported speedup does not establish equivalent behavior for _load_yaml consumers.

ci-wins.md measures two local Make targets inside an active Python 3.12 environment. The workflow uses Python 3.14 and separate steps after poetry install. Neither the proposed interpreter path nor a 1.5x job speedup was verified there. Cache savings are unmeasured. Leave CI and actions.lock unchanged.
