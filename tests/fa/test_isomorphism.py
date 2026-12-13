"""Isomorphisme structurel de DFA, indépendamment des noms des états."""

import pytest

from automata_extensions.fa import ExtendedDFA


def _dfa(
    states: set[str],
    transitions: dict[str, dict[str, str]],
    initial: str,
    finals: set[str],
    *,
    alphabet: set[str] | None = None,
    partial: bool = False,
) -> ExtendedDFA:
    return ExtendedDFA(
        states=states,
        input_symbols={"a"} if alphabet is None else alphabet,
        transitions=transitions,
        initial_state=initial,
        final_states=finals,
        allow_partial=partial,
    )


def test_renamed_dfa_with_unreachable_states_is_isomorphic() -> None:
    left = _dfa(
        {"start", "accept", "unused"},
        {
            "start": {"a": "accept"},
            "accept": {"a": "accept"},
            "unused": {"a": "unused"},
        },
        "start",
        {"accept"},
    )
    right = _dfa(
        {"x", "y", "z"},
        {"x": {"a": "y"}, "y": {"a": "y"}, "z": {"a": "z"}},
        "x",
        {"y"},
    )

    assert left.is_isomorphic(right)
    assert right.is_isomorphic(left)
    assert left.states == frozenset({"start", "accept", "unused"})
    assert right.states == frozenset({"x", "y", "z"})


def test_same_language_does_not_imply_isomorphism() -> None:
    one_loop = _dfa(
        {"start", "unused"},
        {"start": {"a": "start"}, "unused": {"a": "unused"}},
        "start",
        {"start", "unused"},
    )
    moves_to_sink = _dfa(
        {"s", "t"},
        {"s": {"a": "t"}, "t": {"a": "t"}},
        "s",
        {"s", "t"},
    )

    assert one_loop.is_equivalent(moves_to_sink)
    assert not one_loop.is_isomorphic(moves_to_sink)


def test_partial_transition_and_extra_state_change_structure() -> None:
    partial = _dfa(
        {"q"}, {"q": {}}, "q", set(), partial=True
    )
    loop = _dfa(
        {"r"}, {"r": {"a": "r"}}, "r", set()
    )
    extra = _dfa(
        {"r", "unused"},
        {"r": {"a": "r"}, "unused": {"a": "unused"}},
        "r",
        set(),
    )

    assert partial.is_equivalent(loop)
    assert not partial.is_isomorphic(loop)
    assert not loop.is_isomorphic(extra)


def test_alphabet_and_final_states_are_preserved() -> None:
    left = _dfa({"q"}, {"q": {"a": "q"}}, "q", {"q"})
    different_alphabet = _dfa(
        {"r"}, {"r": {"b": "r"}}, "r", {"r"}, alphabet={"b"}
    )
    different_finality = _dfa(
        {"r"}, {"r": {"a": "r"}}, "r", set()
    )

    assert not left.is_isomorphic(different_alphabet)
    assert not left.is_isomorphic(different_finality)
    with pytest.raises(TypeError, match="DFA"):
        left.is_isomorphic(object())
