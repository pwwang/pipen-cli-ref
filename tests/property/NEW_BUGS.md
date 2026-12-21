# New bug found while property testing

## Empty section still emits an orphan heading when its title is replaced with a value that normalizes differently

`pipen_cli_ref.py` decides whether a formatted section is empty with:

```python
key = title_replaces.get(key, key)
val = format_section(val, title=key, show_hidden=args.show_hidden_items)
if val.rstrip("\n").lstrip("#").strip() == key:
    continue
```

`format_section` treats a falsy title as "use the section name" (`title or
section._get_meta("name")`), and the emptiness check strips the rendered heading
while comparing against the raw replacement string `key`. As a result, an empty
section is not skipped when `replace_titles` supplies an empty value or a title
with leading/trailing whitespace.

### Minimal reproducer

```python
import types, tempfile, pathlib
from pipen import Proc
import pipen_cli_ref

class P(Proc):
    """Summary.

    Args:
    """

with tempfile.TemporaryDirectory() as d:
    args = types.SimpleNamespace(
        destdir=d,
        show_hidden_items=False,
        replace_titles=["Args="],       # or ["Args=  Args  "]
        hide_sections=None,
        replace=None,
    )
    pipen_cli_ref.generate_doc(P, args, 1, 1)
    print(repr((pathlib.Path(d) / "P.md").read_text()))
```

### Expected

The explicitly empty `Args` section should be omitted, as it is when
`replace_titles=None` or `replace_titles=["Args=Args"]`; output should contain no
`## Args` heading.

### Actual

- `replace_titles=["Args="]` writes `'# P\n\nSummary.\n\n\n\n## Args\n\n\n\n'`.
- `replace_titles=["Args=  Args  "]` writes
  `'# P\n\nSummary.\n\n\n\n##   Args  \n\n\n\n'`.

This violates the invariant that an empty rendered section body never produces a
heading; the tests intentionally filter replacement titles to non-empty,
whitespace-trimmed values so the suite stays green.
