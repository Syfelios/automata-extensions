"""Opérations composables sur les langages réguliers."""

from automata_extensions import RegularLanguage
from automata_extensions.fa import ExtendedDFA, ExtendedNFA


def test_regular_language_operations_and_conversions() -> None:
    a = RegularLanguage.from_regex("a", {"a", "b"})
    b = RegularLanguage.from_regex("b", {"a", "b"})

    assert isinstance(a.to_nfa(), ExtendedNFA)
    assert a.to_nfa() is not a.automaton
    assert isinstance(a.to_dfa(), ExtendedDFA)
    assert a.accepts("a") and not a.accepts("b")
    assert "a" in a
    assert all(a.union(b).accepts(word) for word in ("a", "b"))
    assert a.concatenate(b).accepts("ab")
    assert not a.concatenate(b).accepts("ba")
    assert all(a.star().accepts(word) for word in ("", "a", "aaa"))
    assert a.concatenate(b).reverse().accepts("ba")
    assert all(a.shuffle(b).accepts(word) for word in ("ab", "ba"))
    assert not a.shuffle(b).accepts("aa")
    assert a.to_regex() is not None
    assert a.enumerate(2) == ("a",)
    assert a.to_grammar().derive("a").word == "a"
    assert a.to_cfg().derive("a").word == "a"
    assert a.to_cfg().to_npda().accepts_input("a")
    assert a.accepts("a")


def test_regular_language_empty_and_from_automaton() -> None:
    empty = RegularLanguage.from_regex(None, {"a"})
    assert not empty.accepts("") and not empty.accepts("a")
    assert empty.star().accepts("")
    assert empty.to_cfg().accepts("") is False

    original = ExtendedNFA.from_regex("a*", input_symbols={"a"})
    copied = RegularLanguage.from_automaton(original)
    assert copied.accepts("aaa")
    assert copied.automaton is not original
