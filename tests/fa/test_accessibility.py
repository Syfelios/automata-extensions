"""Tests du calcul des états accessibles."""

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA


def test_dfa_accessible_states_exclude_unreachable_component() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
            "q2": {"a": "q2"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert dfa.accessible_states() == frozenset({"q0", "q1"})
    assert dfa.is_accessible("q0")
    assert dfa.is_accessible("q1")
    assert not dfa.is_accessible("q2")
    assert not dfa.is_accessible("unknown")
    assert dfa.states == frozenset({"q0", "q1", "q2"})
    assert dfa.transitions["q2"]["a"] == "q2"


def test_single_state_with_empty_language_is_accessible() -> None:
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )

    assert dfa.accessible_states() == frozenset({"q0"})


def test_nfa_accessible_states_follow_epsilon_transitions() -> None:
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}},
            "q2": {},
            "q3": {"a": {"q3"}},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    assert nfa.accessible_states() == frozenset({"q0", "q1", "q2"})
    assert nfa.is_accessible("q2")
    assert not nfa.is_accessible("q3")
    assert nfa.transitions["q0"][""] == frozenset({"q1"})


def test_gnfa_ignores_absent_arcs_but_follows_epsilon() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
            "q2": {"a": "q2"},
        },
        initial_state="q0",
        final_states={"q1"},
    )
    gnfa = ExtendedGNFA.from_dfa(dfa)

    assert isinstance(gnfa, ExtendedGNFA)
    assert gnfa.accessible_states() == gnfa.states - {"q2"}
    assert gnfa.final_state in gnfa.accessible_states()
