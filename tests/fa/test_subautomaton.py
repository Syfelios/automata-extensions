"""Sous-automates induits des DFA, NFA et GNFA."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA


def test_dfa_subautomaton_removes_outgoing_arcs_and_preserves_original() -> None:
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

    result = dfa.subautomaton({"q0", "q1"})

    assert isinstance(result, ExtendedDFA)
    assert result.states == frozenset({"q0", "q1"})
    assert result.transitions["q0"] == {"a": "q1"}
    assert result.allow_partial
    assert dfa.states == frozenset({"q0", "q1", "sink"})
    with pytest.raises(ValueError, match="initial"):
        dfa.subautomaton({"q1"})
    with pytest.raises(ValueError, match="inconnus"):
        dfa.subautomaton({"q0", "absent"})


def test_nfa_subautomaton_keeps_only_selected_epsilon_destinations() -> None:
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q1", "q2"}}, "q1": {}, "q2": {}},
        initial_state="q0",
        final_states={"q1", "q2"},
    )

    result = nfa.subautomaton({"q0", "q1"})

    assert isinstance(result, ExtendedNFA)
    assert result.transitions["q0"][""] == frozenset({"q1"})
    assert result.final_states == frozenset({"q1"})
    assert nfa.final_states == frozenset({"q1", "q2"})


def test_gnfa_subautomaton_requires_its_final_state() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q1"}},
        initial_state="q0",
        final_states={"q1"},
    )
    gnfa = ExtendedGNFA.from_dfa(dfa)

    with pytest.raises(ValueError, match="final"):
        gnfa.subautomaton(gnfa.states - {gnfa.final_state})

    result = gnfa.subautomaton(gnfa.states - {"q0"})
    assert isinstance(result, ExtendedGNFA)
    result.validate()
