"""Property tests for pipen-cli-ref documentation generation.

The fix d458aa0c made ``generate_doc`` omit a section heading whenever the
formatted section body is empty, rather than special-casing only an empty
``Envs`` section.  The tests below encode the general invariants:

  * a section heading is emitted iff that section has visible content;
  * empty, whitespace-only, hidden-only and hidden sections never leave an
    orphan heading (including after title replacement);
  * visible content is preserved, hidden content is not leaked, and repeated
    generation is deterministic.
"""
from __future__ import annotations

import itertools
import types
import warnings

from hypothesis import HealthCheck, given, settings, strategies as st
from pipen import Proc

import pipen_cli_ref


_COUNTER = itertools.count()

_SETTINGS = settings(
    max_examples=50,
    deadline=None,
    database=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)

_SECTION_POOL = (
    "Args",
    "Returns",
    "Raises",
    "Warns",
    "Envs",
    "Items",
    "Notes",
    "Examples",
    "References",
    "See Also",
    "Todo",
    "Text",
    "Σημειώσεις",
)

_ITEM_SECTIONS = frozenset(
    {"Args", "Returns", "Raises", "Warns", "Envs", "Items"}
)

_CONTENT_ALPHABET = "abcXYZ Δδ-_.012"
_KEY_ALPHABET = "abcXYZΔδ_-012"
_TITLE_ALPHABET = "abcXYZ Δδ-_012"

content_text = (
    st.text(alphabet=_CONTENT_ALPHABET, min_size=1, max_size=10)
    .map(str.strip)
    .filter(lambda s: bool(s) and not s.endswith(":") and not s.startswith("|"))
)
key_text = (
    st.text(alphabet=_KEY_ALPHABET, min_size=1, max_size=8)
    .map(str.strip)
    .filter(bool)
)
title_text = (
    st.text(alphabet=_TITLE_ALPHABET, min_size=1, max_size=10)
    .map(str.strip)
    .filter(lambda s: bool(s) and "=" not in s and s.strip() == s)
)
noise_key = st.one_of(
    st.sampled_from(_SECTION_POOL),
    st.text(alphabet=_KEY_ALPHABET, max_size=8).map(str.strip).filter(bool),
)


@st.composite
def doc_scenarios(draw):
    """Build a Proc docstring plus a description of its section contents."""
    if not draw(st.booleans()):
        return None, []

    names = draw(
        st.lists(
            st.sampled_from(_SECTION_POOL),
            unique=True,
            max_size=5,
        )
    )
    lines = ["Summary text."]
    specs = []

    for idx, name in enumerate(names):
        if name in _ITEM_SECTIONS:
            items = []
            sec_lines = []
            nitems = draw(st.integers(min_value=0, max_value=2))
            for item_idx in range(nitems):
                # '@' is outside both alphabets, so names/markers are unique
                # across the whole document even after Hypothesis shrinking.
                item_name = f"{draw(key_text)}@{idx}@{item_idx}"
                hidden = draw(st.booleans())
                help_text = f"{draw(content_text)} marker{idx}_{item_idx}"
                attr = " (hidden)" if hidden else ""
                items.append(
                    {"name": item_name, "hidden": hidden, "help": help_text}
                )
                sec_lines.append(f"    {item_name}{attr}: {help_text}")
            specs.append(
                {
                    "idx": idx,
                    "name": name,
                    "kind": "items",
                    "items": items,
                    "lines": sec_lines,
                }
            )
            lines.append(f"{name}:")
            lines.extend(sec_lines)
        else:
            text_lines = []
            sec_lines = []
            nlines = draw(st.integers(min_value=0, max_value=2))
            for line_idx in range(nlines):
                text = f"{draw(content_text)} markert{idx}_{line_idx}"
                text_lines.append(text)
                sec_lines.append(f"    {text}")
            specs.append(
                {
                    "idx": idx,
                    "name": name,
                    "kind": "text",
                    "items": [],
                    "lines": text_lines,
                }
            )
            lines.append(f"{name}:")
            lines.extend(sec_lines)

    return "\n".join(lines) + "\n", specs


@st.composite
def option_scenarios(draw):
    """Draw a doc scenario together with hide/title-replacement options."""
    docstring, specs = draw(doc_scenarios())
    show_hidden = draw(st.booleans())
    names = [spec["name"] for spec in specs]

    if names:
        title_map = draw(
            st.dictionaries(
                st.sampled_from(names),
                title_text,
                max_size=min(3, len(names)),
            )
        )
        hidden_choices = draw(
            st.sets(st.sampled_from(names), max_size=min(3, len(names)))
        )
    else:
        title_map = {}
        hidden_choices = set()

    noise = draw(st.lists(noise_key, max_size=2, unique=True))
    hide_sections = list(dict.fromkeys([*hidden_choices, *noise]))
    return docstring, specs, show_hidden, title_map, hide_sections


def _make_proc(docstring):
    proc_name = f"Proc{next(_COUNTER)}"
    return type(proc_name, (Proc,), {"__doc__": docstring})


def _make_args(
    tmp_path,
    *,
    show_hidden=False,
    replace_titles=None,
    hide_sections=None,
):
    return types.SimpleNamespace(
        destdir=str(tmp_path),
        show_hidden_items=show_hidden,
        replace_titles=replace_titles,
        hide_sections=hide_sections,
        replace=None,
    )


def _generate(proc, args, tmp_path):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        pipen_cli_ref.generate_doc(proc, args, 1, 1)
    return (tmp_path / f"{proc.name}.md").read_text(encoding="utf8")


def _section_visible(spec, show_hidden):
    if spec["kind"] == "text":
        return any(line.strip() for line in spec["lines"])
    return any(show_hidden or not item["hidden"] for item in spec["items"])


def _parse_sections(content):
    headings = []
    bodies = []
    current = None
    for line in content.splitlines():
        if line.startswith("## "):
            headings.append(line[3:])
            current = []
            bodies.append(current)
        elif current is not None:
            current.append(line)
    return headings, ["\n".join(body) for body in bodies]


def _assert_section_output(
    content,
    specs,
    *,
    show_hidden,
    hide_set,
    title_map,
):
    headings, bodies = _parse_sections(content)

    visible_specs = [
        spec
        for spec in specs
        if spec["name"] not in hide_set
        and _section_visible(spec, show_hidden)
    ]
    expected = [
        title_map.get(spec["name"], spec["name"]) for spec in visible_specs
    ]

    # No orphan/empty headings, and no expected heading missing or reordered.
    assert headings == expected

    for spec, body in zip(visible_specs, bodies):
        assert body.strip(), f"empty body under heading {spec['name']!r}"
        if spec["kind"] == "text":
            for line in spec["lines"]:
                assert line in body
        else:
            for item in spec["items"]:
                if show_hidden or not item["hidden"]:
                    assert f"`{item['name']}`" in body
                    assert item["help"] in body

    visible_ids = {id(spec) for spec in visible_specs}
    for spec in specs:
        if id(spec) in visible_ids:
            continue
        if spec["kind"] == "text":
            for line in spec["lines"]:
                marker = line.rsplit(" ", 1)[-1]
                assert marker not in content
                assert line not in content
        else:
            for item in spec["items"]:
                if spec["name"] in hide_set or not (
                    show_hidden or not item["hidden"]
                ):
                    assert item["help"] not in content
                    assert f"`{item['name']}`" not in content


@_SETTINGS
@given(doc_and_specs=doc_scenarios(), show_hidden=st.booleans())
def test_generate_doc_omits_empty_sections(
    tmp_path,
    doc_and_specs,
    show_hidden,
):
    docstring, specs = doc_and_specs
    proc = _make_proc(docstring)
    args = _make_args(tmp_path, show_hidden=show_hidden)

    content = _generate(proc, args, tmp_path)
    _assert_section_output(
        content,
        specs,
        show_hidden=show_hidden,
        hide_set=set(),
        title_map={},
    )

    # Re-running overwrites deterministically without duplicating/appending.
    assert _generate(proc, args, tmp_path) == content


@_SETTINGS
@given(scenario=option_scenarios())
def test_generate_doc_options_preserve_emptiness_and_visibility(
    tmp_path,
    scenario,
):
    docstring, specs, show_hidden, title_map, hide_sections = scenario
    proc = _make_proc(docstring)
    replace_titles = (
        [f"{old}={new}" for old, new in title_map.items()] or None
    )
    args = _make_args(
        tmp_path,
        show_hidden=show_hidden,
        replace_titles=replace_titles,
        hide_sections=hide_sections or None,
    )
    snapshot_titles = (
        list(args.replace_titles) if args.replace_titles is not None else None
    )
    snapshot_hide = (
        list(args.hide_sections) if args.hide_sections is not None else None
    )

    content = _generate(proc, args, tmp_path)
    _assert_section_output(
        content,
        specs,
        show_hidden=show_hidden,
        hide_set=set(hide_sections),
        title_map=title_map,
    )

    # Option lists are not mutated by generation.
    assert args.replace_titles == snapshot_titles
    assert args.hide_sections == snapshot_hide
