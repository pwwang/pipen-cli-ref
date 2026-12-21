# Mapping: pipen-cli-ref historical fixes to property tests

- **Repo:** `pipen-cli-ref`
- **Branch:** `property-tests`
- **Base:** `origin/master`
- **Test command:** `/home/pwwang/github/pipen-cli-ref/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q`
- **Test count:** 2

## Tests

### `tests/property/test_generate_doc.py::test_generate_doc_omits_empty_sections`

- **Invariant:** Generating docs for any Proc omits every section heading whose rendered body is empty (empty, whitespace-only, hidden-only, or auto-added sections) while preserving visible content and producing identical output on repeated runs.
- **Primary fix:** `d458aa0cfb93ac9564a8e7a667a6f4e15a87bc34` (`🐛 Fix Hiding section title when section is empty`)
- **Pre-fix buggy behaviour the test should expose:** Before the fix, only an `Envs` section with `len(val) == 0` was skipped; any other empty section (such as an empty `Args`/`Notes` section, hidden-only section, or the auto-added empty `Input`/`Output` sections) still emitted its `## <title>` heading with an empty body.
- **Related commits:** `d458aa0cfb93ac9564a8e7a667a6f4e15a87bc34`

### `tests/property/test_generate_doc.py::test_generate_doc_options_preserve_emptiness_and_visibility`

- **Invariant:** Title replacement, hidden-section filtering, and show-hidden filtering never emit orphan section headings and section visibility is decided by the same filtering applied to section bodies, without mutating the option lists.
- **Primary fix:** `d458aa0cfb93ac9564a8e7a667a6f4e15a87bc34` (`🐛 Fix Hiding section title when section is empty`)
- **Pre-fix buggy behaviour the test should expose:** Before the fix, emptiness was checked only for the original `Envs` key and before formatting, so empty or hidden-only sections that were title-replaced or hidden-item-filtered still produced headings with empty rendered bodies.
- **Related commits:** `d458aa0cfb93ac9564a8e7a667a6f4e15a87bc34`

## Commits

| SHA | Date | Module | Subject | Test / Reason |
| --- | --- | --- | --- | --- |
| `d458aa0cfb93ac9564a8e7a667a6f4e15a87bc34` | 2023-10-21 | `pipen_cli_ref.py` | 🐛 Fix Hiding section title when section is empty | `tests/property/test_generate_doc.py::test_generate_doc_omits_empty_sections` |
| `5e32c6f669dc298a20aa8060b00fe3e107ae1cb6` | 2023-10-21 | `-` | 💚 Fix CI | CI workflow configuration only - no runtime change |

## New bugs discovered

While writing these tests a bug in the current code was found and is documented with a minimal reproducer in `tests/property/NEW_BUGS.md`; library code was not patched here:

- Empty section still emits an orphan heading when its title is replaced with a value that normalizes differently

## Pre-fix verification (parent run)

Each test's `pre_fix_commit` was checked out in a temporary git worktree, `tests/property/` was copied there, and the test was run with the repository venv (`PYTHONPATH=<worktree>`). "failed" = an assertion failed on pre-fix code; "errored" = collection/import error because a symbol or API used by the test did not exist yet at the pre-fix commit. Raw results: `tests/property/verification.json`.

| test nodeid | pre-fix commit | result at pre-fix | observed |
|---|---|---|---|
| `tests/property/test_generate_doc.py::test_generate_doc_omits_empty_sections` | `f7973f38cc5b033ec3bbcd8f11d9a7097a20bd4b` | failed (assertion) at pre-fix | 1 failed in 0.44s |
| `tests/property/test_generate_doc.py::test_generate_doc_options_preserve_emptiness_and_visibility` | `f7973f38cc5b033ec3bbcd8f11d9a7097a20bd4b` | failed (assertion) at pre-fix | 1 failed in 1.68s |

Summary: 2 mapped tests; failed (assertion): 2.
