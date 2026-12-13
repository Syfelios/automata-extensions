"""États distinguables et classes d'équivalence d'un DFA."""

from automata_extensions.fa import ExtendedDFA


def test_distinguishable_pairs_and_equivalent_states() -> None:
    dfa = ExtendedDFA(
        states={"start", "accept", "dead1", "dead2"},
        input_symbols={"a", "b"},
        transitions={
            "start": {"a": "accept", "b": "dead1"},
            "accept": {"a": "dead1", "b": "dead1"},
            "dead1": {"a": "dead1", "b": "dead1"},
            "dead2": {"a": "dead2", "b": "dead2"},
        },
        initial_state="start",
        final_states={"accept"},
    )

    pairs = dfa.distinguishable_state_pairs()
    classes = dfa.equivalent_state_classes()

    assert frozenset({"accept", "dead1"}) in pairs
    assert frozenset({"start", "dead1"}) in pairs
    assert frozenset({"dead1", "dead2"}) not in pairs
    assert classes == frozenset(
        {
            frozenset({"start"}),
            frozenset({"accept"}),
            frozenset({"dead1", "dead2"}),
        }
    )
    assert dfa.states == frozenset({"start", "accept", "dead1", "dead2"})


def test_partial_dfa_treats_missing_transition_as_rejecting_sink() -> None:
    dfa = ExtendedDFA(
        states={"start", "other", "accept"},
        input_symbols={"a"},
        transitions={
            "start": {},
            "other": {"a": "accept"},
            "accept": {},
        },
        initial_state="start",
        final_states={"accept"},
        allow_partial=True,
    )

    pairs = dfa.distinguishable_state_pairs()

    assert frozenset({"start", "other"}) in pairs
    assert frozenset({"start", "accept"}) in pairs
    assert dfa.equivalent_state_classes() == frozenset(
        {frozenset({"start"}), frozenset({"other"}), frozenset({"accept"})}
    )
    assert dfa.transitions["start"] == {}


def test_all_states_equivalent_for_empty_language() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2"},
            "q2": {"a": "q2"},
        },
        initial_state="q0",
        final_states=set(),
    )

    assert dfa.distinguishable_state_pairs() == frozenset()
    assert dfa.equivalent_state_classes() == frozenset(
        {frozenset({"q0", "q1", "q2"})}
    )


def test_distinguishability_propagates_over_several_letters() -> None:
    dfa = ExtendedDFA(
        states={"p", "r", "final", "q", "dead"},
        input_symbols={"a"},
        transitions={
            "p": {"a": "r"},
            "r": {"a": "final"},
            "final": {"a": "final"},
            "q": {"a": "dead"},
            "dead": {"a": "dead"},
        },
        initial_state="p",
        final_states={"final"},
    )

    assert frozenset({"p", "q"}) in dfa.distinguishable_state_pairs()


def test_single_state_and_empty_alphabet() -> None:
    dfa = ExtendedDFA(
        states={"q"},
        input_symbols=set(),
        transitions={"q": {}},
        initial_state="q",
        final_states={"q"},
    )

    assert dfa.distinguishable_state_pairs() == frozenset()
    assert dfa.equivalent_state_classes() == frozenset({frozenset({"q"})})
