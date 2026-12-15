# Implicit invariants — `pipen-cli-ref`

Scope: `pipen-cli-ref` API reference generator (single module).

Status legend: **proven** = step-by-step argument from cited lines (plus tests where noted); **argued-only** = argued from cited lines and/or a bounded hypothesis search, not a proof; **counterexample found** = minimized failing case saved as an `xfail` test in `tests/test_invariants.py`; **unverified** = not established.

| ID | Invariant | Location | Status | Opt-relevant | Evidence |
|----|-----------|----------|--------|--------------|----------|
| INV-1 | `generate_doc` writes exactly one file `<destdir>/<proc.name>.md` per process, with Summary as `# <name>` and non-empty sections rendered as `## <Section>` | `pipen_cli_ref.py:56-107` | proven | No | Argument: header is `f'# {proc.name}\n\n{summary}\n\n'` (72); sections iterate `anno` skipping Summary and hidden keys (84-86), skip sections whose rendered markdown equals just the title (90-91); output file path built at 105-107. Existing tests cover CLI; argued from code for I/O. |
| INV-2 | `--replace-titles`, `--replace`, `--hide-sections`, `--show-hidden-items` transformations are pure text operations applied before writing | `pipen_cli_ref.py:73-103` | proven | No | Argument: replacements are parsed as `old=new` with split('=',1) and invalid entries exit(1) (74-82,95-102); hides filtered at 85; all edits accumulate into `doc` then single write (107). Argued from code. |
| INV-3 | Documentation reflects the process docstring at generation time | `pipen_cli_ref.py:66; pipen_annotate/annotate.py:141-164, 270-273` | argued-only | YES — inherits pipen-annotate's stale-cache counterexample when the docstring is reformatted after first `annotate()` | Argument: `generate_doc` calls `annotate(proc)` (66); `annotate` memoizes in `cls.__meta__`. Flagged via pipen-annotate INV-2. Argued-only for this repo. |
| INV-4 | `load_pipeline` restores `sys.argv` after loading | `pipen/utils.py:870-918 (dependency)` | proven | No | Argument: `try/finally` restores `sys.argv = old_argv` (877, 915-916). Cross-repo dependency; argued from dependency code. |

## Details
### INV-1
- Invariant: `generate_doc` writes exactly one file `<destdir>/<proc.name>.md` per process, with Summary as `# <name>` and non-empty sections rendered as `## <Section>`
- Location: `pipen_cli_ref.py:56-107`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: header is `f'# {proc.name}\n\n{summary}\n\n'` (72); sections iterate `anno` skipping Summary and hidden keys (84-86), skip sections whose rendered markdown equals just the title (90-91); output file path built at 105-107. Existing tests cover CLI; argued from code for I/O.

### INV-2
- Invariant: `--replace-titles`, `--replace`, `--hide-sections`, `--show-hidden-items` transformations are pure text operations applied before writing
- Location: `pipen_cli_ref.py:73-103`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: replacements are parsed as `old=new` with split('=',1) and invalid entries exit(1) (74-82,95-102); hides filtered at 85; all edits accumulate into `doc` then single write (107). Argued from code.

### INV-3
- Invariant: Documentation reflects the process docstring at generation time
- Location: `pipen_cli_ref.py:66; pipen_annotate/annotate.py:141-164, 270-273`
- Status: **argued-only**
- Optimization relevance: YES — inherits pipen-annotate's stale-cache counterexample when the docstring is reformatted after first `annotate()`
- Evidence: Argument: `generate_doc` calls `annotate(proc)` (66); `annotate` memoizes in `cls.__meta__`. Flagged via pipen-annotate INV-2. Argued-only for this repo.

### INV-4
- Invariant: `load_pipeline` restores `sys.argv` after loading
- Location: `pipen/utils.py:870-918 (dependency)`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: `try/finally` restores `sys.argv = old_argv` (877, 915-916). Cross-repo dependency; argued from dependency code.
