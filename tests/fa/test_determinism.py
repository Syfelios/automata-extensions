"""Déterminisme des DFA et NFA."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA


def test_all_dfa_are_deterministic_even_when_partial() -> None:
    dfa = ExtendedDFA(
        states={"q"},
        input_symbols={"a"},
        transitions={"q": {}},
        initial_state="q",
        final_states=set(),
        allow_partial=True,
    )

    assert dfa.is_deterministic()


def test_nfa_with_one_destination_per_symbol_is_deterministic() -> None:
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": {"q1"}}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
    )

    assert nfa.is_deterministic()


def test_nfa_with_choice_or_epsilon_is_not_deterministic() -> None:
    choice = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": {"q0", "q1"}}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
    )
    epsilon = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q1"}}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
    )

    assert not choice.is_deterministic()
    assert not epsilon.is_deterministic()


def test_gnfa_has_no_determinism_predicate() -> None:
    dfa = ExtendedDFA(
        states={"q"},
        input_symbols={"a"},
        transitions={"q": {"a": "q"}},
        initial_state="q",
        final_states={"q"},
    )
    gnfa = ExtendedGNFA.from_dfa(dfa)

    with pytest.raises(TypeError, match="DFA ou un NFA"):
        gnfa.is_deterministic()
