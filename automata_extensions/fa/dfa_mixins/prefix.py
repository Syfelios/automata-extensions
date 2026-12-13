"""Fermeture par préfixe et sous-langage préfixe clos des DFA."""

from typing import Self


class PrefixMixin:
    """Construit des langages préfixes à partir d'un DFA."""

    def is_prefix_closed(self) -> bool:
        """Indique si tout préfixe d'un mot accepté est aussi accepté.

        Returns
        -------
        bool
            ``True`` si chaque état utile est final.

        Complexity
        ----------
        O(|Q| + |E|) en temps et en espace.
        """
        return self.useful_states() <= self.final_states

    def prefix_closure(self) -> Self:
        """Retourne le plus petit langage préfixe clos contenant le langage.

        Returns
        -------
        Self
            Nouveau DFA dont les états coaccessibles sont finaux.

        Complexity
        ----------
        O(|Q| + |E|) en temps et en espace.
        """
        parameters = dict(self.input_parameters)
        parameters["final_states"] = self.coaccessible_states()
        return self.__class__(**parameters)

    def largest_prefix_closed_sublanguage(self) -> Self:
        """Retourne le plus grand sous-langage préfixe clos du langage.

        Returns
        -------
        Self
            Nouveau DFA partiel dont les chemins acceptés restent dans
            des états finaux de l'automate d'origine.

        Complexity
        ----------
        O(|Q| + |E|) en temps et en espace.

        Notes
        -----
        Si l'état initial n'est pas final, le résultat est le langage vide :
        tout langage préfixe clos non vide contient le mot vide.
        """
        transitions = {
            state: {
                symbol: destination
                for symbol, destination in self.transitions[state].items()
                if state in self.final_states and destination in self.final_states
            }
            for state in self.states
        }
        parameters = dict(self.input_parameters)
        parameters["transitions"] = transitions
        parameters["allow_partial"] = True
        return self.__class__(**parameters)
