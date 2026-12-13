"""Fermeture epsilon, élimination et déterminisation des NFA."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def epsilon_nfa() -> ExtendedNFA:
    return ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}, "": {"q3"}},
            "q2": {"b": {"q2"}},
            "q3": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )


def test_epsilon_closure_of_state_and_set(epsilon_nfa: ExtendedNFA) -> None:
    assert epsilon_nfa.epsilon_closure("q0") == frozenset({"q0", "q1", "q3"})
    assert epsilon_nfa.epsilon_closure({"q0", "q2"}) == frozenset(
        {"q0", "q1", "q2", "q3"}
    )
    assert epsilon_nfa.epsilon_closure(set()) == frozenset()
    with pytest.raises(ValueError):
        epsilon_nfa.epsilon_closure("unknown")


def test_eliminate_epsilon_preserves_language(epsilon_nfa: ExtendedNFA) -> None:
    result = epsilon_nfa.eliminate_epsilon()

    assert isinstance(result, ExtendedNFA)
    assert result is not epsilon_nfa
    assert all("" not in paths for paths in result.transitions.values())
    assert "" in epsilon_nfa.transitions["q0"]
    assert all(
        result.accepts_input(word) == epsilon_nfa.accepts_input(word)
        for word in ("", "a", "ab", "abb", "b", "aa")
    )


def test_determinization_preserves_language_and_extended_type(
    epsilon_nfa: ExtendedNFA,
) -> None:
    dfa = epsilon_nfa.determinize()

    assert isinstance(dfa, ExtendedDFA)
    assert isinstance(epsilon_nfa.to_dfa(), ExtendedDFA)
    assert all(isinstance(state, frozenset) for state in dfa.states)
    assert all(
        dfa.accepts_input(word) == epsilon_nfa.accepts_input(word)
        for word in ("", "a", "ab", "abb", "b", "aa")
    )
