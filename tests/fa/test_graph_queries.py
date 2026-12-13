"""Atteignabilité depuis un état et prédécesseurs immédiats."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA


def test_dfa_reachable_and_predecessor_states() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q1"}, "q2": {"a": "q1"}},
        initial_state="q0",
        final_states={"q1"},
    )

    assert dfa.reachable_states("q2") == frozenset({"q2", "q1"})
    assert dfa.predecessor_states("q1") == frozenset({"q0", "q1", "q2"})
    assert dfa.predecessor_states("q0") == frozenset()
    with pytest.raises(ValueError):
        dfa.reachable_states("absent")
    with pytest.raises(ValueError):
        dfa.predecessor_states("absent")


def test_nfa_epsilon_and_gnfa_absent_arcs() -> None:
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q1"}}, "q1": {"a": {"q2"}}, "q2": {}},
        initial_state="q0",
        final_states={"q2"},
    )
    assert nfa.reachable_states("q0") == frozenset({"q0", "q1", "q2"})
    assert nfa.predecessor_states("q1") == frozenset({"q0"})

    gnfa = ExtendedGNFA.from_nfa(nfa)
    assert gnfa.predecessor_states(gnfa.initial_state) == frozenset()
    assert gnfa.final_state in gnfa.reachable_states(gnfa.initial_state)
