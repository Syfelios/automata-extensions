"""Grammaires algébriques, reconnaissance Earley et arbres de dérivation."""

import json
from collections import deque
from collections.abc import Hashable, Iterable, Mapping
from dataclasses import dataclass
from types import MappingProxyType


@dataclass(frozen=True)
class ParseTree:
    """Nœud immuable d'un arbre de dérivation algébrique."""

    symbol: Hashable
    children: tuple["ParseTree", ...] = ()
    terminal: bool = False

    @property
    def word(self) -> str:
        """Mot produit par l'arbre ; une production vide donne ``""``."""
        if self.terminal:
            return str(self.symbol)
        return "".join(child.word for child in self.children)

    def to_dot(self) -> str:
        """Retourne un diagramme DOT de l'arbre en O(nombre de nœuds)."""
        lines = ["digraph Derivation {", "  node [shape=circle];"]
        counter = 0

        def visit(node: ParseTree) -> int:
            nonlocal counter
            identifier = counter
            counter += 1
            label = json.dumps(str(node.symbol), ensure_ascii=False)
            shape = "box" if node.terminal else "circle"
            lines.append(f"  n{identifier} [label={label}, shape={shape}];")
            if not node.children and not node.terminal:
                epsilon = counter
                counter += 1
                lines.append(f'  n{epsilon} [label="ε", shape=box];')
                lines.append(f"  n{identifier} -> n{epsilon};")
            for child in node.children:
                child_id = visit(child)
                lines.append(f"  n{identifier} -> n{child_id};")
            return identifier

        visit(self)
        lines.append("}")
        return "\n".join(lines) + "\n"


_Item = tuple[Hashable, tuple[Hashable, ...], int, int]


class ContextFreeGrammar:
    """Grammaire hors-contexte à productions immuables.

    Chaque production est un tuple de terminaux ou non-terminaux. Le tuple
    vide représente epsilon. Les terminaux sont des caractères uniques et
    les ensembles de terminaux et non-terminaux sont disjoints.
    """

    def __init__(
        self,
        nonterminals: Iterable[Hashable],
        terminals: Iterable[str],
        productions: Mapping[Hashable, Iterable[Iterable[Hashable]]],
        start: Hashable,
    ) -> None:
        self.nonterminals = frozenset(nonterminals)
        self.terminals = frozenset(terminals)
        if not self.nonterminals or start not in self.nonterminals:
            raise ValueError("Le non-terminal initial doit exister")
        if self.nonterminals & self.terminals:
            raise ValueError("Terminaux et non-terminaux doivent être disjoints")
        if any(not isinstance(t, str) or len(t) != 1 for t in self.terminals):
            raise ValueError("Les terminaux doivent être des caractères uniques")
        if set(productions) - self.nonterminals:
            raise ValueError("Production définie pour un non-terminal inconnu")
        copied = {
            state: tuple(tuple(rhs) for rhs in productions.get(state, ()))
            for state in self.nonterminals
        }
        alphabet = self.nonterminals | self.terminals
        if any(symbol not in alphabet for rules in copied.values()
               for rhs in rules for symbol in rhs):
            raise ValueError("Symbole inconnu dans une production")
        self.productions = MappingProxyType(copied)
        self.start = start

    def _chart(self, word: str) -> list[set[_Item]]:
        """Construit les ensembles d'items Earley pour chaque préfixe."""
        n = len(word)
        chart: list[set[_Item]] = [set() for _ in range(n + 1)]
        # Le marqueur est distinct de tous les non-terminaux de la grammaire.
        marker = object()
        start_item: _Item = (marker, (self.start,), 0, 0)
        chart[0].add(start_item)
        for position in range(n + 1):
            agenda = deque(chart[position])

            def add(item: _Item) -> None:
                if item not in chart[position]:
                    chart[position].add(item)
                    agenda.append(item)

            while agenda:
                lhs, rhs, dot, origin = agenda.popleft()
                if dot == len(rhs):
                    for parent in tuple(chart[origin]):
                        parent_lhs, parent_rhs, parent_dot, parent_origin = parent
                        if parent_dot < len(parent_rhs) and parent_rhs[parent_dot] == lhs:
                            add((parent_lhs, parent_rhs, parent_dot + 1, parent_origin))
                else:
                    symbol = rhs[dot]
                    if symbol in self.nonterminals:
                        for rule in self.productions[symbol]:
                            add((symbol, rule, 0, position))
                        # Les productions epsilon déjà terminées à ce même
                        # endroit peuvent compléter un item ajouté plus tard.
                        if any(item[0] == symbol and item[2] == len(item[1])
                               and item[3] == position for item in chart[position]):
                            add((lhs, rhs, dot + 1, origin))
                    elif position < n and word[position] == symbol:
                        chart[position + 1].add((lhs, rhs, dot + 1, origin))
        return chart

    def accepts(self, word: str) -> bool:
        """Décide l'appartenance par Earley, y compris avec récursion gauche.

        Pour une grammaire fixe, la complexité est cubique en longueur du
        mot dans le pire cas. Une lettre hors de l'alphabet est rejetée.
        """
        if not isinstance(word, str):
            raise TypeError("Le mot doit être une chaîne")
        if any(letter not in self.terminals for letter in word):
            return False
        chart = self._chart(word)
        return any(
            lhs not in self.nonterminals and rhs == (self.start,)
            and dot == 1 and origin == 0
            for lhs, rhs, dot, origin in chart[len(word)]
        )

    def to_npda(self):
        """Construit un NPDA équivalent par expansion du sommet de pile.

        Les productions remplacent leur non-terminal gauche par le membre
        droit, puis chaque terminal est consommé en le dépilant. Le premier
        symbole d'une production devient le sommet de pile. La taille de
        l'automate est linéaire en taille totale des productions.

        Notes
        -----
        Comme tout simulateur naïf de PDA, celui de ``automata-lib`` peut
        explorer indéfiniment des expansions epsilon pour certains mots
        rejetés par une grammaire à récursion non consommante. Pour décider
        l'appartenance, préférer ``accepts()`` (Earley).
        """
        from automata.pda.npda import NPDA

        labels = {
            symbol: f"N{index}"
            for index, symbol in enumerate(sorted(self.nonterminals, key=repr))
        }
        bottom = "__bottom__"
        stack_symbols = set(labels.values()) | set(self.terminals) | {bottom}
        transitions: dict[str, dict[str, dict[str, set[tuple[str, str | tuple[str, ...]]]]]] = {
            "start": {"": {bottom: {("loop", (labels[self.start], bottom))}}},
            "loop": {"": {bottom: {("accept", "")}}},
            "accept": {},
        }
        for lhs, rules in self.productions.items():
            destinations = transitions["loop"][""]
            for rhs in rules:
                replacement = tuple(
                    labels[symbol] if symbol in self.nonterminals else symbol
                    for symbol in rhs
                )
                destinations.setdefault(labels[lhs], set()).add(
                    ("loop", replacement if replacement else "")
                )
        for terminal in self.terminals:
            transitions["loop"].setdefault(terminal, {})[terminal] = {
                ("loop", "")
            }
        return NPDA(
            states={"start", "loop", "accept"},
            input_symbols=self.terminals,
            stack_symbols=stack_symbols,
            transitions=transitions,
            initial_state="start",
            initial_stack_symbol=bottom,
            final_states={"accept"},
            acceptance_mode="final_state",
        )

    def derive(self, word: str) -> ParseTree | None:
        """Retourne un arbre d'une dérivation de ``word``, ou ``None``.

        La recherche utilise les items Earley pour éliminer les segments
        impossibles. En grammaire ambiguë, le nombre de découpages explorés
        peut être exponentiel ; le premier arbre trouvé est retourné.
        """
        if not isinstance(word, str):
            raise TypeError("Le mot doit être une chaîne")
        if any(letter not in self.terminals for letter in word):
            return None
        chart = self._chart(word)
        n = len(word)
        completed = {
            (lhs, origin, end)
            for end, items in enumerate(chart)
            for lhs, rhs, dot, origin in items
            if lhs in self.nonterminals and dot == len(rhs)
        }
        if (self.start, 0, n) not in completed:
            return None

        def parse_nonterminal(
            symbol: Hashable, left: int, right: int,
            active: frozenset[tuple[Hashable, int, int]],
        ) -> ParseTree | None:
            key = (symbol, left, right)
            if key not in completed or key in active:
                return None
            path = active | {key}
            for rhs in self.productions[symbol]:
                children = parse_sequence(rhs, left, right, path)
                if children is not None:
                    return ParseTree(symbol, children)
            return None

        def parse_sequence(
            rhs: tuple[Hashable, ...], left: int, right: int,
            active: frozenset[tuple[Hashable, int, int]],
        ) -> tuple[ParseTree, ...] | None:
            if not rhs:
                return () if left == right else None
            first, *rest = rhs
            tail = tuple(rest)
            if first in self.terminals:
                if left >= right or word[left] != first:
                    return None
                suffix = parse_sequence(tail, left + 1, right, active)
                return None if suffix is None else (ParseTree(first, terminal=True), *suffix)
            for middle in range(left, right + 1):
                child = parse_nonterminal(first, left, middle, active)
                if child is None:
                    continue
                suffix = parse_sequence(tail, middle, right, active)
                if suffix is not None:
                    return (child, *suffix)
            return None

        return parse_nonterminal(self.start, 0, n, frozenset())
