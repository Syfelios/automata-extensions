"""États coaccessibles et états utiles des automates finis."""

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA


def test_dfa_coaccessibility_includes_unreachable_path_to_final() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
            "q2": {"a": "q1"},
            "q3": {"a": "q3"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert dfa.coaccessible_states() == frozenset({"q0", "q1", "q2"})
    assert dfa.useful_states() == frozenset({"q0", "q1"})
    assert dfa.is_coaccessible("q2")
    assert not dfa.is_coaccessible("q3")
    assert not dfa.is_coaccessible("unknown")
    assert dfa.transitions["q2"]["a"] == "q1"


def test_empty_language_has_no_coaccessible_or_useful_states() -> None:
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )

    assert dfa.coaccessible_states() == frozenset()
    assert dfa.useful_states() == frozenset()
    assert not dfa.is_coaccessible("q0")


def test_nfa_coaccessibility_follows_epsilon_backwards() -> None:
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}},
            "q2": {},
            "q3": {"a": {"q2"}},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    assert nfa.coaccessible_states() == frozenset({"q0", "q1", "q2", "q3"})
    assert nfa.useful_states() == frozenset({"q0", "q1", "q2"})


def test_gnfa_uses_its_singular_final_state() -> None:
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

    assert gnfa.final_state in gnfa.coaccessible_states()
    assert gnfa.initial_state in gnfa.coaccessible_states()
    assert "q2" not in gnfa.coaccessible_states()
