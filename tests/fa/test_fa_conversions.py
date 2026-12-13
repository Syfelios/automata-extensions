"""Conversions entre DFA, NFA, GNFA et expressions régulières."""

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA


def test_dfa_to_nfa_and_reverse_preserve_expected_languages() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q1"}, "q1": {"b": "q2"}, "q2": {}},
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )

    nfa = dfa.to_nfa()
    reversed_nfa = dfa.reverse()

    assert isinstance(nfa, ExtendedNFA)
    assert isinstance(reversed_nfa, ExtendedNFA)
    assert nfa.accepts_input("ab")
    assert not nfa.accepts_input("ba")
    assert reversed_nfa.accepts_input("ba")
    assert not reversed_nfa.accepts_input("ab")


def test_to_regex_matches_original_language() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q1"}, "q1": {"b": "q1"}},
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )
    nfa = dfa.to_nfa()
    gnfa = ExtendedGNFA.from_dfa(dfa)

    for automaton in (dfa, nfa, gnfa):
        regex = automaton.to_regex()
        assert isinstance(regex, str)
        from_regex = ExtendedNFA.from_regex(regex, input_symbols={"a", "b"})
        assert all(
            from_regex.accepts_input(word) == dfa.accepts_input(word)
            for word in ("", "a", "ab", "abb", "b", "aa")
        )


def test_empty_language_regex_is_none() -> None:
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )

    assert dfa.to_regex() is None
