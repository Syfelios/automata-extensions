"""Questions de vacuité et de finitude du langage reconnu."""

from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA


class LanguageMixin:
    """Interroge le langage sans modifier l'automate."""

    def is_empty(self) -> bool:
        """Indique si aucun mot n'est accepté par l'automate.

        Returns
        -------
        bool
            ``True`` si le langage est vide.

        Complexity
        ----------
        O(|Q| + |E|) au plus pour le parcours des automates finis.

        Notes
        -----
        Utilise ``DFA.isempty()`` lorsqu'il existe ; pour NFA et GNFA,
        vérifie si un état final est atteignable.
        """
        if isinstance(self, DFA):
            return self.isempty()
        return not self.useful_states()

    def is_finite(self) -> bool:
        """Indique si le langage accepté contient un nombre fini de mots.

        Returns
        -------
        bool
            ``True`` pour un langage fini, y compris le langage vide.

        Complexity
        ----------
        DFA : celle de ``DFA.isfinite()``. NFA : potentiellement
        exponentielle en nombre d'états à cause de la déterminisation.
        GNFA : peut aussi être exponentielle lors de l'élimination d'états.

        Notes
        -----
        Délègue à ``automata-lib`` : déterminisation d'un NFA, et conversion
        GNFA → regex → NFA lorsque nécessaire. Une boucle epsilon seule
        n'implique pas un langage infini.
        """
        if isinstance(self, DFA):
            return self.isfinite()
        if isinstance(self, NFA):
            dfa = DFA.from_nfa(self, minify=False)
            return dfa.isfinite()
        if isinstance(self, GNFA):
            regex = self.to_regex()
            if regex is None:
                return True
            nfa = NFA.from_regex(regex, input_symbols=self.input_symbols)
            dfa = DFA.from_nfa(nfa, minify=False)
            return dfa.isfinite()
        raise TypeError("is_finite() exige un DFA, NFA ou GNFA")
