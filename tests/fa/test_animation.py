"""Étapes affichées par l'animation HTML."""

import json
import re
import shutil

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


def _frames(html: str) -> list[dict]:
    match = re.search(r"const frames = (\[.*?\]);", html, re.DOTALL)
    assert match is not None
    return json.loads(match.group(1))


@pytest.mark.skipif(shutil.which("dot") is None, reason="Graphviz absent")
def test_animate_partial_dfa_including_rejection() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )
    frames = _frames(dfa.animate("aa"))
    assert [frame["names"] for frame in frames] == [["q0"], ["q1"], []]
    assert [frame["accepting"] for frame in frames] == [False, True, False]
    assert dfa.transitions["q1"] == {}


@pytest.mark.skipif(shutil.which("dot") is None, reason="Graphviz absent")
def test_animate_nfa_includes_epsilon_closure() -> None:
    nfa = ExtendedNFA(
        states={"s", "t"},
        input_symbols={"a", "b"},
        transitions={"s": {"": {"t"}}, "t": {"a": {"t"}}},
        initial_state="s",
        final_states={"t"},
    )
    frames = _frames(nfa.animate("b"))
    assert frames[0]["names"] == ["s", "t"]
    assert frames[0]["accepting"]
    assert frames[1]["names"] == []
    with pytest.raises(ValueError):
        nfa.animate("c")
