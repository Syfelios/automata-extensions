"""Opérations de niveau 2 héritées de automata-lib."""

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


def _single_letter(symbol: str) -> ExtendedNFA:
    return ExtendedNFA(
        states={"start", "end"},
        input_symbols={"a", "b"},
        transitions={"start": {symbol: {"end"}}, "end": {}},
        initial_state="start",
        final_states={"end"},
    )


def test_nfa_union_intersection_concatenation_and_kleene_star() -> None:
    only_a = _single_letter("a")
    only_b = _single_letter("b")

    union = only_a.union(only_b)
    intersection = only_a.intersection(only_b)
    concatenation = only_a.concatenate(only_b)
    star = only_a.kleene_star()

    assert all(
        isinstance(result, ExtendedNFA)
        for result in (union, intersection, concatenation, star)
    )
    assert union.accepts_input("a")
    assert union.accepts_input("b")
    assert not union.accepts_input("ab")
    assert intersection.is_empty()
    assert concatenation.accepts_input("ab")
    assert not concatenation.accepts_input("a")
    assert star.accepts_input("")
    assert star.accepts_input("a")
    assert star.accepts_input("aaa")
    assert not star.accepts_input("b")
    assert only_a.states == frozenset({"start", "end"})
    assert only_b.transitions["start"]["b"] == frozenset({"end"})


def test_dfa_union_intersection_and_difference_preserve_extended_type() -> None:
    all_a = ExtendedDFA(
        states={"q"},
        input_symbols={"a", "b"},
        transitions={"q": {"a": "q"}},
        initial_state="q",
        final_states={"q"},
        allow_partial=True,
    )
    all_b = ExtendedDFA(
        states={"r"},
        input_symbols={"a", "b"},
        transitions={"r": {"b": "r"}},
        initial_state="r",
        final_states={"r"},
        allow_partial=True,
    )

    union = all_a.union(all_b)
    intersection = all_a.intersection(all_b)
    difference = all_a.difference(all_b)

    assert all(
        isinstance(result, ExtendedDFA)
        for result in (union, intersection, difference)
    )
    assert union.accepts_input("a")
    assert union.accepts_input("b")
    assert not union.accepts_input("ab")
    assert intersection.accepts_input("")
    assert not intersection.accepts_input("a")
    assert difference.accepts_input("a")
    assert not difference.accepts_input("")
    assert all_a.final_states == frozenset({"q"})
