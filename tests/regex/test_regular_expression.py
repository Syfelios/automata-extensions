"""AST public et automate construit à partir des dérivées."""

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.regex import RegularExpression


def test_derivative_dfa_matches_thompson_language() -> None:
    expression = RegularExpression("(a|b)*abb")
    dfa = expression.to_dfa({"a", "b"})
    reference = ExtendedNFA.from_regex("(a|b)*abb", input_symbols={"a", "b"})

    assert isinstance(dfa, ExtendedDFA)
    assert dfa.is_equivalent(reference.determinize())
    assert expression.ast == expression.simplify().ast
    assert expression.derivative("a").to_regex() is not None
    assert not expression.nullable()


def test_regex_algebra_and_boundary_languages() -> None:
    empty = RegularExpression(None)
    epsilon = RegularExpression("()")
    a = RegularExpression("a")

    assert empty.to_regex() is None
    assert not empty.to_dfa({"a"}).accepts_input("")
    assert epsilon.nullable()
    assert epsilon.to_dfa({"a"}).accepts_input("")
    assert not epsilon.to_dfa({"a"}).accepts_input("a")
    assert a.derivative("a").nullable()
    assert a.union(empty).to_regex() == "a"
    assert a.concatenate(epsilon).to_regex() == "a"
    assert a.star().to_dfa({"a"}).accepts_input("aaa")
    assert isinstance(a.to_nfa({"a"}), ExtendedNFA)
