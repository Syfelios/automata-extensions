"""Minimisation de Brzozowski et conversion par équations d'Arden."""

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


def _ends_with_ab() -> ExtendedDFA:
    return ExtendedDFA(
        states={"q0", "q1", "q2", "unused"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q1", "b": "q2"},
            "q2": {"a": "q1", "b": "q0"},
            "unused": {"a": "unused", "b": "unused"},
        },
        initial_state="q0",
        final_states={"q2"},
    )


def test_brzozowski_minimization_is_equivalent_and_removes_unreachable() -> None:
    original = _ends_with_ab()

    minimal = original.brzozowski_minimize()

    assert isinstance(minimal, ExtendedDFA)
    assert minimal is not original
    assert minimal.is_equivalent(original)
    assert minimal.is_minimal()
    assert len(minimal.states) == 3
    assert len(original.states) == 4


def test_brzozowski_handles_empty_language() -> None:
    empty = ExtendedDFA(
        states={"q"},
        input_symbols={"a"},
        transitions={"q": {"a": "q"}},
        initial_state="q",
        final_states=set(),
    )

    minimal = empty.brzozowski_minimize()

    assert isinstance(minimal, ExtendedDFA)
    assert minimal.is_empty()
    assert minimal.is_minimal()


def test_arden_regex_is_equivalent_to_original_dfa() -> None:
    dfa = _ends_with_ab()

    expression = dfa.to_regex_arden()

    assert isinstance(expression, str)
    from_regex = ExtendedNFA.from_regex(expression, input_symbols={"a", "b"})
    assert isinstance(from_regex, ExtendedNFA)
    assert from_regex.determinize().is_equivalent(dfa)
    assert dfa.states == frozenset({"q0", "q1", "q2", "unused"})


def test_arden_handles_partial_and_epsilon_languages() -> None:
    only_ab = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q1"}, "q1": {"b": "q2"}, "q2": {}},
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )
    epsilon = ExtendedDFA(
        states={"q"},
        input_symbols={"a"},
        transitions={"q": {}},
        initial_state="q",
        final_states={"q"},
        allow_partial=True,
    )

    expression = only_ab.to_regex_arden()
    assert isinstance(expression, str)
    assert ExtendedNFA.from_regex(
        expression, input_symbols={"a", "b"}
    ).determinize().is_equivalent(only_ab)
    assert epsilon.to_regex_arden() == "()"


def test_arden_returns_none_for_empty_language() -> None:
    empty = ExtendedDFA(
        states={"q"},
        input_symbols={"a"},
        transitions={"q": {"a": "q"}},
        initial_state="q",
        final_states=set(),
    )

    assert empty.to_regex_arden() is None
