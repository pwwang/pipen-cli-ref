# Property tests for pipen-cli-ref

Hypothesis tests for documentation-generation invariants restored by the fix
hiding empty section titles: no orphan headings for empty/hidden/filtered/replaced
sections; visible content preserved; deterministic output.

Run from the worktree root:

```bash
/home/pwwang/github/pipen-cli-ref/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q
```

Hypothesis: max_examples=50, deadline=None, database=None; function_scoped_fixture
health check suppressed (unique Proc names per example, tmp_path shared).
Offline/deterministic; temp files only under tmp_path. Files: test_generate_doc.py, mapping.json, MAPPING.md, NEW_BUGS.md.
