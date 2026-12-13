"""Émondage immuable des DFA, NFA et GNFA."""

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA


def test_dfa_trim_removes_sink_and_unreachable_state() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1", "sink", "unreachable"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "sink"},
            "q1": {"a": "q1", "b": "sink"},
            "sink": {"a": "sink", "b": "sink"},
            "unreachable": {"a": "q1", "b": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    trimmed = dfa.trim()

    assert isinstance(trimmed, ExtendedDFA)
    assert trimmed is not dfa
    assert trimmed.states == frozenset({"q0", "q1"})
    assert trimmed.transitions == {
        "q0": {"a": "q1"},
        "q1": {"a": "q1"},
    }
    assert trimmed.allow_partial
    assert trimmed.is_trim()
    assert not dfa.is_trim()
    assert dfa.states == frozenset({"q0", "q1", "sink", "unreachable"})
    assert all(
        trimmed.accepts_input(word) == dfa.accepts_input(word)
        for word in ("", "a", "aa", "b", "ab", "ba")
    )


def test_nfa_trim_preserves_epsilon_path() -> None:
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2", "sink", "unreachable"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}, "a": {"sink"}},
            "q1": {"a": {"q2"}},
            "q2": {},
            "sink": {"a": {"sink"}},
            "unreachable": {"a": {"q2"}},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    trimmed = nfa.trim()

    assert isinstance(trimmed, ExtendedNFA)
    assert trimmed.states == frozenset({"q0", "q1", "q2"})
    assert trimmed.transitions["q0"][""] == frozenset({"q1"})
    assert "a" not in trimmed.transitions["q0"]
    assert trimmed.is_trim()
    assert trimmed.accepts_input("a") == nfa.accepts_input("a")
    assert trimmed.accepts_input("aa") == nfa.accepts_input("aa")


def test_gnfa_trim_preserves_required_endpoints() -> None:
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
    gnfa = ExtendedGNFA.from_dfa(dfa)

    trimmed = gnfa.trim()

    assert isinstance(trimmed, ExtendedGNFA)
    assert "sink" not in trimmed.states
    assert trimmed.initial_state in trimmed.states
    assert trimmed.final_state in trimmed.states
    assert trimmed.is_trim()
    trimmed.validate()


def test_empty_language_keeps_only_constructor_required_states() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q1"}},
        initial_state="q0",
        final_states=set(),
    )
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": {"q1"}}, "q1": {}},
        initial_state="q0",
        final_states=set(),
    )
    gnfa = ExtendedGNFA.from_dfa(dfa)

    for automaton in (dfa, nfa):
        trimmed = automaton.trim()
        assert trimmed.states == frozenset({"q0"})
        assert trimmed.final_states == frozenset()
        assert not trimmed.is_trim()
        assert not trimmed.accepts_input("a")
        assert trimmed.trim().input_parameters == trimmed.input_parameters

    trimmed_gnfa = gnfa.trim()
    assert trimmed_gnfa.states == frozenset(
        {gnfa.initial_state, gnfa.final_state}
    )
    assert not trimmed_gnfa.is_trim()
    trimmed_gnfa.validate()
