"""Grammaires régulières droites et arbres de dérivation."""

import json
from collections.abc import Hashable, Iterable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

if TYPE_CHECKING:
    from ..fa import ExtendedDFA, ExtendedNFA


@dataclass(frozen=True)
class Production:
    """Règle ``A → aB``, ``A → a``, ``A → B`` ou ``A → ε``.

    ``terminal=None`` signifie epsilon ; ``next_nonterminal=None`` signifie
    que la dérivation s'arrête après cette règle.
    """

    terminal: str | None
    next_nonterminal: Hashable | None


@dataclass(frozen=True)
class DerivationTree:
    """Une dérivation droite, représentée comme un arbre immuable."""

    nonterminal: Hashable
    production: Production
    child: "DerivationTree | None" = None

    @property
    def word(self) -> str:
        """Mot terminal produit par cet arbre."""
        return (self.production.terminal or "") + (
            self.child.word if self.child is not None else ""
        )

    def to_dot(self) -> str:
        """Retourne une représentation DOT de l'arbre de dérivation."""
        lines = ["digraph Derivation {", "  node [shape=box];"]
        counter = 0

        def visit(tree: DerivationTree) -> int:
            nonlocal counter
            node = counter
            counter += 1
            label = json.dumps(str(tree.nonterminal), ensure_ascii=False)
            lines.append(f"  n{node} [label={label}];")
            if tree.production.terminal is not None:
                terminal_node = counter
                counter += 1
                label = json.dumps(tree.production.terminal, ensure_ascii=False)
                lines.append(f"  n{terminal_node} [label={label}, shape=ellipse];")
                lines.append(f"  n{node} -> n{terminal_node};")
            if tree.child is not None:
                child_node = visit(tree.child)
                lines.append(f"  n{node} -> n{child_node};")
            elif tree.production.terminal is None:
                epsilon_node = counter
                counter += 1
                lines.append(f'  n{epsilon_node} [label="ε", shape=ellipse];')
                lines.append(f"  n{node} -> n{epsilon_node};")
            return node

        visit(self)
        lines.append("}")
        return "\n".join(lines) + "\n"


class RegularGrammar:
    """Grammaire régulière droite à productions immuables."""

    def __init__(
        self,
        nonterminals: Iterable[Hashable],
        terminals: Iterable[str],
        productions: Mapping[Hashable, Iterable[Production]],
        start: Hashable,
    ) -> None:
        self.nonterminals = frozenset(nonterminals)
        self.terminals = frozenset(terminals)
        if not self.nonterminals or start not in self.nonterminals:
            raise ValueError("Le non-terminal initial doit exister")
        if None in self.nonterminals:
            raise ValueError("None est réservé pour la fin d'une production")
        if any(
            not isinstance(symbol, str) or len(symbol) != 1
            for symbol in self.terminals
        ):
            raise ValueError("Les terminaux doivent être des caractères uniques")
        if set(productions) - self.nonterminals:
            raise ValueError("Production définie pour un non-terminal inconnu")

        copied = {
            state: tuple(productions.get(state, ()))
            for state in self.nonterminals
        }
        for rules in copied.values():
            for rule in rules:
                if not isinstance(rule, Production):
                    raise TypeError("Chaque règle doit être une Production")
                if rule.terminal is not None and rule.terminal not in self.terminals:
                    raise ValueError("Terminal inconnu dans une production")
                if (
                    rule.next_nonterminal is not None
                    and rule.next_nonterminal not in self.nonterminals
                ):
                    raise ValueError("Non-terminal inconnu dans une production")
        self.productions = MappingProxyType(copied)
        self.start = start

    @classmethod
    def from_dfa(cls, dfa: DFA) -> "RegularGrammar":
        """Associe états/non-terminaux et transitions/règles droites."""
        productions = {
            state: [
                Production(symbol, destination)
                for symbol, destination in dfa.transitions[state].items()
            ]
            for state in dfa.states
        }
        for state in dfa.final_states:
            productions[state].append(Production(None, None))
        return cls(dfa.states, dfa.input_symbols, productions, dfa.initial_state)

    @classmethod
    def from_nfa(cls, nfa: NFA) -> "RegularGrammar":
        """Traduit aussi les choix et transitions epsilon d'un NFA."""
        productions = {
            state: [
                Production(symbol or None, destination)
                for symbol, destinations in nfa.transitions.get(state, {}).items()
                for destination in destinations
            ]
            for state in nfa.states
        }
        for state in nfa.final_states:
            productions[state].append(Production(None, None))
        return cls(nfa.states, nfa.input_symbols, productions, nfa.initial_state)

    def to_nfa(self) -> "ExtendedNFA":
        """Construit un NFA étendu équivalent à la grammaire.

        Les règles ``A → a`` mènent à un nouvel état final. Les règles
        ``A → B`` deviennent des transitions epsilon.
        """
        from ..fa import ExtendedNFA

        terminal_only = any(
            rule.terminal is not None and rule.next_nonterminal is None
            for rules in self.productions.values()
            for rule in rules
        )
        final_sink: Hashable = ("__grammar_final__",)
        while final_sink in self.nonterminals:
            final_sink = (*final_sink, "_")

        states = set(self.nonterminals)
        if terminal_only:
            states.add(final_sink)
        finals = {final_sink} if terminal_only else set()
        transitions: dict[Hashable, dict[str, set[Hashable]]] = {
            state: {} for state in states
        }

        for state, rules in self.productions.items():
            for rule in rules:
                if rule.terminal is None and rule.next_nonterminal is None:
                    finals.add(state)
                    continue
                symbol = rule.terminal or ""
                destination = (
                    rule.next_nonterminal
                    if rule.next_nonterminal is not None
                    else final_sink
                )
                transitions[state].setdefault(symbol, set()).add(destination)

        return ExtendedNFA(
            states=states,
            input_symbols=self.terminals,
            transitions=transitions,
            initial_state=self.start,
            final_states=finals,
        )

    def to_dfa(self) -> "ExtendedDFA":
        """Déterminise le NFA associé à la grammaire."""
        return self.to_nfa().determinize()

    def derive(self, word: str) -> DerivationTree | None:
        """Construit une dérivation de ``word``, ou renvoie ``None``.

        Une paire (non-terminal, position) déjà sur le chemin est ignorée :
        refaire un cycle epsilon ne peut créer un nouveau mot. Le premier
        arbre trouvé suit l'ordre des règles fournies au constructeur.

        La recherche peut être exponentielle pour une grammaire ambiguë.
        """
        if not isinstance(word, str):
            raise TypeError("Le mot à dériver doit être une chaîne")

        def search(
            state: Hashable, position: int, path: frozenset[tuple[Hashable, int]]
        ) -> DerivationTree | None:
            key = (state, position)
            if key in path:
                return None
            next_path = path | {key}
            for rule in self.productions[state]:
                if rule.terminal is not None:
                    if position >= len(word) or word[position] != rule.terminal:
                        continue
                    next_position = position + 1
                else:
                    next_position = position
                if rule.next_nonterminal is None:
                    if next_position == len(word):
                        return DerivationTree(state, rule)
                    continue
                child = search(rule.next_nonterminal, next_position, next_path)
                if child is not None:
                    return DerivationTree(state, rule, child)
            return None

        return search(self.start, 0, frozenset())
