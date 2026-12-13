"""Mots témoins de la non-équivalence de DFA."""

import pytest

from automata_extensions.fa import ExtendedDFA


def _exactly_a() -> ExtendedDFA:
    return ExtendedDFA(
        states={0, 1}, input_symbols={"a", "b"},
        transitions={0: {"a": 1}, 1: {}},
        initial_state=0, final_states={1}, allow_partial=True,
    )


def test_distinguishing_word_is_shortest_and_preserves_inputs() -> None:
    a = _exactly_a()
    b = ExtendedDFA(
        states={"s", "f"}, input_symbols={"a", "b"},
        transitions={"s": {"b": "f"}, "f": {}},
        initial_state="s", final_states={"f"}, allow_partial=True,
    )
    assert a.distinguishing_word(b) == "a"
    assert a.distinguishing_word(a.copy()) is None
    assert a.accepts_input("a") and b.accepts_input("b")


def test_distinguishing_word_can_be_empty() -> None:
    a = _exactly_a()
    epsilon = ExtendedDFA(
        states={0}, input_symbols={"a", "b"}, transitions={0: {}},
        initial_state=0, final_states={0}, allow_partial=True,
    )
    assert a.distinguishing_word(epsilon) == ""
    with pytest.raises(ValueError):
        a.distinguishing_word(ExtendedDFA(
            states={0}, input_symbols={"c"}, transitions={0: {}},
            initial_state=0, final_states=set(), allow_partial=True,
        ))
