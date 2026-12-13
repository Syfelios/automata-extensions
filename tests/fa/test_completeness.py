"""Complétude des DFA et compatibilité avec automata-lib."""

import pytest

from automata.base.exceptions import InvalidStateError

from automata_extensions.fa import ExtendedDFA


def test_partial_dfa_complete_adds_sink_without_changing_language() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q1"}},
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    completed = dfa.complete(trap_state="sink")

    assert isinstance(completed, ExtendedDFA)
    assert not dfa.is_complete()
    assert completed.is_complete()
    assert completed.states == frozenset({"q0", "q1", "sink"})
    assert completed.transitions["q0"]["b"] == "sink"
    assert completed.transitions["sink"] == {"a": "sink", "b": "sink"}
    assert all(
        completed.accepts_input(word) == dfa.accepts_input(word)
        for word in ("", "a", "aa", "b", "ab", "ba")
    )
    assert dfa.states == frozenset({"q0", "q1"})
    assert "b" not in dfa.transitions["q0"]


def test_complete_dfa_returns_a_new_copy() -> None:
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )

    completed = dfa.complete()
    assert dfa.is_complete()
    assert isinstance(completed, ExtendedDFA)
    assert completed is not dfa
    assert completed.input_parameters == dfa.input_parameters


def test_existing_trap_name_is_rejected_when_needed() -> None:
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states=set(),
        allow_partial=True,
    )

    with pytest.raises(InvalidStateError):
        dfa.complete(trap_state="q0")


def test_trim_then_complete_and_inherited_complement() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1", "sink"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "sink"},
            "q1": {"a": "q1", "b": "sink"},
            "sink": {"a": "sink", "b": "sink"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    completed = dfa.trim().complete()
    complemented = completed.complement(minify=False)

    assert completed.is_complete()
    assert isinstance(complemented, ExtendedDFA)
    assert all(
        completed.accepts_input(word) == dfa.accepts_input(word)
        and complemented.accepts_input(word) != dfa.accepts_input(word)
        for word in ("", "a", "aa", "b", "ab", "ba")
    )
