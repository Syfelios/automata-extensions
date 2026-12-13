"""Cycles et composantes fortement connexes des automates finis."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA


def test_unreachable_cycle_counts_globally_but_not_from_initial() -> None:
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q1"}},
            "q1": {"a": {"q2"}},
            "q2": {},
            "q3": {"a": {"q3"}},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    assert nfa.has_cycle()
    assert not nfa.has_cycle_from("q0")
    assert nfa.has_cycle_from("q3")
    with pytest.raises(ValueError, match="État inconnu"):
        nfa.has_cycle_from("absent")


def test_epsilon_cycle_and_strong_connection_in_nfa() -> None:
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q1"}}, "q1": {"a": {"q0"}}},
        initial_state="q0",
        final_states={"q1"},
    )

    assert nfa.has_cycle_from("q0")
    assert nfa.strongly_connected_components() == frozenset(
        {frozenset({"q0", "q1"})}
    )
    assert nfa.is_strongly_connected()


def test_dfa_components_include_unreachable_states() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"},
            "q2": {"a": "q2"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert dfa.strongly_connected_components() == frozenset(
        {frozenset({"q0", "q1"}), frozenset({"q2"})}
    )
    assert dfa.has_cycle_from("q0")
    assert not dfa.is_strongly_connected()


def test_single_state_without_loop_is_strongly_connected_but_acyclic() -> None:
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states=set(),
        allow_partial=True,
    )

    assert not dfa.has_cycle()
    assert not dfa.has_cycle_from("q0")
    assert dfa.strongly_connected_components() == frozenset(
        {frozenset({"q0"})}
    )
    assert dfa.is_strongly_connected()


def test_gnfa_follows_only_real_arcs() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q1"}},
        initial_state="q0",
        final_states={"q1"},
    )
    gnfa = ExtendedGNFA.from_dfa(dfa)

    assert gnfa.has_cycle()
    assert gnfa.has_cycle_from(gnfa.initial_state)
    assert not gnfa.has_cycle_from(gnfa.final_state)
    assert frozenset({gnfa.final_state}) in gnfa.strongly_connected_components()
    assert not gnfa.is_strongly_connected()
