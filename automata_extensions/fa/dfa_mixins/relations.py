"""Noms pédagogiques pour les relations et la minimisation des DFA."""

from collections import deque
from collections.abc import Hashable
from typing import Self

from automata.fa.dfa import DFA


class DFARelationsMixin:
    """Délègue les décisions de langage à automata-lib 9.2.0."""

    def minimize(self, retain_names: bool = False) -> Self:
        """Retourne un DFA minimal équivalent sans modifier l'original.

        Parameters
        ----------
        retain_names
            Conserve les noms des états quand c'est possible.

        Returns
        -------
        Self
            Nouvel ``ExtendedDFA`` produit par ``DFA.minify()``.

        Complexity
        ----------
        Celle de l'algorithme de Hopcroft utilisé par automata-lib.
        """
        return self.minify(retain_names=retain_names)

    def is_minimal(self) -> bool:
        """Indique si aucun état ne peut être supprimé ou fusionné.

        Returns
        -------
        bool
            ``True`` si l'automate a autant d'états que sa minimisation.

        Complexity
        ----------
        Celle de ``DFA.minify()``.
        """
        return len(self.states) == len(self.minify().states)

    def is_included_in(self, other: DFA) -> bool:
        """Indique si chaque mot accepté ici est aussi accepté par ``other``.

        Parameters
        ----------
        other
            DFA dont le langage est comparé au nôtre.

        Returns
        -------
        bool
            Résultat de ``DFA.issubset(other)``.

        Complexity
        ----------
        Celle du parcours du produit de deux DFA dans automata-lib.
        """
        return self.issubset(other)

    def is_equivalent(self, other: DFA) -> bool:
        """Indique si les deux DFA reconnaissent le même langage.

        Les alphabets doivent être identiques, comme dans ``DFA.__eq__``.

        Parameters
        ----------
        other
            DFA comparé à l'automate courant.

        Returns
        -------
        bool
            Résultat de l'égalité de langage de automata-lib.

        Complexity
        ----------
        Celle de l'algorithme d'équivalence de automata-lib.
        """
        return self == other

    def distinguishing_word(self, other: DFA) -> str | None:
        """Retourne un plus court mot accepté par un seul des deux DFA.

        Un BFS du produit parcourt aussi un état puits virtuel pour les
        transitions absentes. ``None`` signifie que les langages sont égaux.
        Le temps et l'espace sont O((|Q1|+1)(|Q2|+1)|Σ|).

        Raises
        ------
        TypeError
            Si ``other`` n'est pas un DFA.
        ValueError
            Si les alphabets sont différents.
        """
        if not isinstance(other, DFA):
            raise TypeError("Un DFA est requis")
        if self.input_symbols != other.input_symbols:
            raise ValueError("Les alphabets doivent être identiques")
        sink = object()
        start: tuple[Hashable, Hashable] = (
            self.initial_state, other.initial_state
        )
        queue = deque([(start, "")])
        seen = {start}
        while queue:
            (left, right), word = queue.popleft()
            if (left in self.final_states) != (right in other.final_states):
                return word
            for symbol in sorted(self.input_symbols):
                next_left = (
                    self.transitions[left].get(symbol, sink)
                    if left is not sink else sink
                )
                next_right = (
                    other.transitions[right].get(symbol, sink)
                    if right is not sink else sink
                )
                target = (next_left, next_right)
                if target not in seen:
                    seen.add(target)
                    queue.append((target, word + symbol))
        return None

    def is_disjoint(self, other: DFA) -> bool:
        """Indique si les deux langages n'ont aucun mot en commun.

        Parameters
        ----------
        other
            DFA comparé à l'automate courant.

        Returns
        -------
        bool
            Résultat de ``DFA.isdisjoint(other)``.

        Complexity
        ----------
        Celle du parcours du produit de deux DFA dans automata-lib.
        """
        return self.isdisjoint(other)

    def is_universal(self) -> bool:
        """Indique si tous les mots sur l'alphabet sont acceptés.

        Le complément d'un DFA partiel est calculé après sa complétion par
        ``automata-lib``. Le résultat est universel si ce complément est vide.

        Returns
        -------
        bool
            ``True`` si le langage vaut Σ*.

        Complexity
        ----------
        Celle de la complétion et du test de vacuité de automata-lib.
        """
        complement = self.complement(minify=False)
        return complement.isempty()
