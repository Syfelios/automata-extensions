"""Vacuïté et finitude pour DFA, NFA et GNFA."""

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA


def test_dfa_language_predicates_delegate_to_automata_lib() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q1"}},
        initial_state="q0",
        final_states={"q1"},
    )
    empty_dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )

    assert not dfa.is_empty()
    assert not dfa.is_finite()
    assert empty_dfa.is_empty()
    assert empty_dfa.is_finite()


def test_nfa_epsilon_cycle_accepting_only_empty_word_is_finite() -> None:
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q1"}}, "q1": {"": {"q0"}}},
        initial_state="q0",
        final_states={"q1"},
    )

    assert nfa.has_cycle()
    assert not nfa.is_empty()
    assert nfa.is_finite()


def test_nfa_consuming_cycle_makes_language_infinite() -> None:
    nfa = ExtendedNFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": {"q0"}}},
        initial_state="q0",
        final_states={"q0"},
    )

    assert not nfa.is_empty()
    assert not nfa.is_finite()


def test_gnfa_finite_and_empty_languages() -> None:
    finite_dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )
    empty_dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )

    finite_gnfa = ExtendedGNFA.from_dfa(finite_dfa)
    empty_gnfa = ExtendedGNFA.from_dfa(empty_dfa)

    assert not finite_gnfa.is_empty()
    assert finite_gnfa.is_finite()
    assert empty_gnfa.is_empty()
    assert empty_gnfa.is_finite()
