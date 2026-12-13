"""Fermeture par préfixe et plus grand sous-langage préfixe clos."""

from automata_extensions.fa import ExtendedDFA


def _only_ab() -> ExtendedDFA:
    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q1"}, "q1": {"b": "q2"}, "q2": {}},
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )


def test_prefix_closure_of_single_word() -> None:
    original = _only_ab()

    closed = original.prefix_closure()

    assert isinstance(closed, ExtendedDFA)
    assert not original.is_prefix_closed()
    assert closed.is_prefix_closed()
    assert all(closed.accepts_input(word) for word in ("", "a", "ab"))
    assert not closed.accepts_input("b")
    assert not original.accepts_input("a")
    assert original.final_states == frozenset({"q2"})


def test_largest_prefix_closed_sublanguage() -> None:
    original = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q1", "b": "q2"}, "q1": {}, "q2": {}},
        initial_state="q0",
        final_states={"q0", "q2"},
        allow_partial=True,
    )

    sublanguage = original.largest_prefix_closed_sublanguage()

    assert isinstance(sublanguage, ExtendedDFA)
    assert sublanguage.is_prefix_closed()
    assert sublanguage.accepts_input("")
    assert sublanguage.accepts_input("b")
    assert not sublanguage.accepts_input("a")
    assert original.transitions["q0"]["a"] == "q1"
    assert original.accepts_input("b")


def test_largest_prefix_closed_sublanguage_of_single_nonempty_word_is_empty() -> None:
    original = _only_ab()

    sublanguage = original.largest_prefix_closed_sublanguage()

    assert sublanguage.is_empty()
    assert sublanguage.is_prefix_closed()
    assert not sublanguage.accepts_input("")
    assert original.accepts_input("ab")


def test_empty_language_is_prefix_closed() -> None:
    empty = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )

    assert empty.is_prefix_closed()
    assert empty.prefix_closure().is_empty()
    assert empty.largest_prefix_closed_sublanguage().is_empty()
