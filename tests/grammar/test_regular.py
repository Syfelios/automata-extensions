"""Conversions automate-grammaire et arbres de dérivation droite."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.grammar import DerivationTree, Production, RegularGrammar


def test_dfa_grammar_roundtrip_and_derivation_tree() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q1"}, "q1": {"b": "q2"}, "q2": {}},
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )

    grammar = RegularGrammar.from_dfa(dfa)
    tree = grammar.derive("ab")
    restored = grammar.to_nfa()

    assert isinstance(tree, DerivationTree)
    assert tree.word == "ab"
    assert "digraph Derivation" in tree.to_dot()
    assert grammar.derive("a") is None
    assert isinstance(restored, ExtendedNFA)
    assert grammar.to_dfa().is_equivalent(dfa)
    assert restored.accepts_input("ab")
    assert not restored.accepts_input("a")
    assert dfa.states == frozenset({"q0", "q1", "q2"})


def test_nfa_epsilon_path_becomes_grammar_derivation() -> None:
    nfa = ExtendedNFA(
        states={"s", "m", "f"},
        input_symbols={"a"},
        transitions={"s": {"": {"m"}}, "m": {"a": {"f"}}, "f": {}},
        initial_state="s",
        final_states={"f"},
    )

    grammar = RegularGrammar.from_nfa(nfa)

    assert grammar.derive("a").word == "a"
    assert grammar.to_nfa().accepts_input("a")
    assert grammar.derive("") is None


def test_terminal_only_rule_and_epsilon_cycle() -> None:
    grammar = RegularGrammar(
        nonterminals={"S"},
        terminals={"a"},
        productions={"S": [Production(None, "S"), Production("a", None)]},
        start="S",
    )

    assert grammar.derive("a").word == "a"
    assert grammar.derive("") is None
    assert grammar.to_nfa().accepts_input("a")
    assert not grammar.to_nfa().accepts_input("aa")


def test_invalid_grammar_rules_are_rejected() -> None:
    with pytest.raises(ValueError, match="initial"):
        RegularGrammar({"S"}, {"a"}, {}, "T")
    with pytest.raises(ValueError, match="Terminal inconnu"):
        RegularGrammar({"S"}, {"a"}, {"S": [Production("b", None)]}, "S")
    with pytest.raises(ValueError, match="Non-terminal inconnu"):
        RegularGrammar({"S"}, {"a"}, {"S": [Production("a", "T")]}, "S")
    with pytest.raises(ValueError, match="réservé"):
        RegularGrammar({None}, {"a"}, {}, None)


def test_empty_language_grammar_has_no_derivation() -> None:
    grammar = RegularGrammar({"S"}, {"a"}, {"S": []}, "S")

    assert grammar.derive("") is None
    assert grammar.derive("a") is None
    assert grammar.to_nfa().is_empty()
