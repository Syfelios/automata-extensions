"""Grammaires algébriques avec epsilon, récursion et arbres."""

import pytest

from automata_extensions.grammar import ContextFreeGrammar, ParseTree


def test_balanced_grammar_accepts_and_derives() -> None:
    grammar = ContextFreeGrammar(
        nonterminals={"S"}, terminals={"a", "b"},
        productions={"S": [(), ("a", "S", "b")]}, start="S",
    )
    for word in ("", "ab", "aabb", "aaabbb"):
        assert grammar.accepts(word)
        tree = grammar.derive(word)
        assert isinstance(tree, ParseTree)
        assert tree.word == word
        assert "digraph" in tree.to_dot()
    for word in ("a", "ba", "abab", "aab"):
        assert not grammar.accepts(word)
        assert grammar.derive(word) is None
    npda = grammar.to_npda()
    assert all(npda.accepts_input(word) for word in ("", "ab", "aabb"))
    assert not npda.accepts_input("aab")


def test_left_recursion_and_ambiguity() -> None:
    left_recursive = ContextFreeGrammar(
        {"S"}, {"a"}, {"S": [("S", "a"), ("a",)]}, "S"
    )
    assert all(left_recursive.accepts(word) for word in ("a", "aa", "aaa"))
    assert left_recursive.derive("aaa").word == "aaa"
    assert not left_recursive.accepts("")

    ambiguous = ContextFreeGrammar(
        {"S"}, {"a"}, {"S": [("S", "S"), ("a",)]}, "S"
    )
    assert ambiguous.accepts("aaa")
    assert ambiguous.derive("aaa").word == "aaa"


def test_epsilon_chain_and_invalid_symbols() -> None:
    grammar = ContextFreeGrammar(
        {"S", "A"}, {"a"}, {"S": [("A",)], "A": [()]}, "S"
    )
    assert grammar.accepts("")
    assert grammar.derive("").word == ""
    assert not grammar.accepts("b")
    with pytest.raises(ValueError):
        ContextFreeGrammar({"S"}, {"a"}, {"S": [("x",)]}, "S")
