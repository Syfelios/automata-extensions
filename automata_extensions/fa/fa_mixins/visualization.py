"""Export des automates finis vers DOT, SVG, PDF et TikZ."""

import json
import os
import shlex
import shutil
import subprocess
import sys
from collections.abc import Hashable
from pathlib import Path

from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA


def _latex_escape(value: str) -> str:
    """Protège un texte utilisé comme étiquette TikZ."""
    replacements = {
        "\\": r"\textbackslash{}",
        "{": r"\{",
        "}": r"\}",
        "%": r"\%",
        "$": r"\$",
        "&": r"\&",
        "#": r"\#",
        "_": r"\_",
        "^": r"\textasciicircum{}",
        "~": r"\textasciitilde{}",
        "ε": r"\(\varepsilon\)",
    }
    return "".join(replacements.get(character, character) for character in value)


class VisualizationMixin:
    """Produit des diagrammes sans dépendance Python de visualisation."""

    def _diagram_states(self) -> tuple[Hashable, ...]:
        """Fixe un ordre d'affichage stable pour les noms d'états usuels."""
        return tuple(
            sorted(self.states, key=lambda state: (type(state).__name__, repr(state)))
        )

    def to_dot(self) -> str:
        """Retourne la description Graphviz DOT de l'automate.

        Les états utilisent des identifiants internes sûrs et leurs noms
        réels restent des étiquettes. Les transitions epsilon des NFA sont
        notées ``ε`` ; les arcs absents des GNFA sont ignorés.

        Returns
        -------
        str
            Source DOT directement utilisable par Graphviz.

        Complexity
        ----------
        O(|Q| log |Q| + |E| log |E|) pour le tri et la sortie.
        """
        states = self._diagram_states()
        identifiers = {state: f"n{index}" for index, state in enumerate(states)}
        finals = (
            {self.final_state} if isinstance(self, GNFA) else self.final_states
        )
        lines = [
            "digraph Automate {",
            "  graph [charset=\"UTF-8\", rankdir=LR];",
            "  node [shape=circle];",
            '  __start__ [shape=point, label=""];',
        ]

        for state in states:
            shape = "doublecircle" if state in finals else "circle"
            label = json.dumps(str(state), ensure_ascii=False)
            lines.append(
                f"  {identifiers[state]} [label={label}, shape={shape}];"
            )
        lines.append(f"  __start__ -> {identifiers[self.initial_state]};")

        for source in states:
            edges: list[tuple[str, Hashable]] = []
            if isinstance(self, DFA):
                edges.extend(
                    (symbol, destination)
                    for symbol, destination in self.transitions[source].items()
                )
            elif isinstance(self, NFA):
                for symbol, destinations in self.transitions[source].items():
                    edges.extend(
                        (symbol or "ε", destination)
                        for destination in destinations
                    )
            elif isinstance(self, GNFA):
                edges.extend(
                    (regex or "ε", destination)
                    for destination, regex in self.transitions.get(source, {}).items()
                    if regex is not None
                )
            else:
                raise TypeError("to_dot() exige un DFA, NFA ou GNFA")

            for label, destination in sorted(
                edges, key=lambda edge: (edge[0], identifiers[edge[1]])
            ):
                quoted_label = json.dumps(label, ensure_ascii=False)
                lines.append(
                    f"  {identifiers[source]} -> {identifiers[destination]} "
                    f"[label={quoted_label}];"
                )

        lines.append("}")
        return "\n".join(lines) + "\n"

    @staticmethod
    def _dot_executable() -> str:
        """Trouve Graphviz sur PATH ou dans l'environnement Conda actif."""
        executable = shutil.which("dot")
        if executable is not None:
            return executable
        conda_dot = Path(sys.prefix) / "Library" / "bin" / "dot.exe"
        if conda_dot.is_file():
            return os.fspath(conda_dot)
        raise RuntimeError(
            "Graphviz introuvable : installez Graphviz ou ajoutez dot au PATH"
        )

    def _render_dot(self, output_format: str) -> bytes:
        """Exécute Graphviz dans un processus séparé avec délai maximal."""
        try:
            result = subprocess.run(
                [self._dot_executable(), f"-T{output_format}"],
                input=self.to_dot().encode("utf-8"),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
                timeout=20,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("Graphviz a dépassé le délai de 20 secondes") from exc
        except OSError as exc:
            raise RuntimeError(f"Impossible de lancer Graphviz : {exc}") from exc
        if result.returncode != 0:
            message = result.stderr.decode("utf-8", errors="replace").strip()
            raise RuntimeError(f"Graphviz a échoué : {message}")
        return result.stdout

    def to_svg(self) -> str:
        """Retourne le diagramme SVG comme texte UTF-8.

        Nécessite l'exécutable optionnel ``dot`` de Graphviz.
        Dans Jupyter : ``display(SVG(automate.to_svg()))``.
        """
        return self._render_dot("svg").decode("utf-8")

    def to_pdf(self) -> bytes:
        """Retourne le diagramme PDF sous forme de bytes.

        Nécessite l'exécutable optionnel ``dot`` de Graphviz.
        Pour enregistrer : ``Path('automate.pdf').write_bytes(automate.to_pdf())``.
        """
        return self._render_dot("pdf")

    def to_tikz(self) -> str:
        """Retourne un environnement TikZ utilisant la disposition Graphviz.

        Nécessite ``dot``. Graphviz fournit les coordonnées ``plain`` ; les
        arcs sont reconstruits avec ces points et les étiquettes sont
        protégées pour LaTeX. Le document appelant doit charger ``tikz``.

        Returns
        -------
        str
            Code ``tikzpicture`` prêt à insérer dans un document LaTeX.
        """
        layout = self._render_dot("plain").decode("utf-8")
        positions: dict[str, tuple[str, str, str]] = {}
        edges = []
        labels = []

        for line in layout.splitlines():
            fields = shlex.split(line)
            if not fields:
                continue
            if fields[0] == "node":
                positions[fields[1]] = (fields[2], fields[3], fields[4])
            elif fields[0] == "edge":
                point_count = int(fields[3])
                points = [
                    (fields[4 + 2 * index], fields[5 + 2 * index])
                    for index in range(point_count)
                ]
                coordinates = " ".join(
                    f"({x}in,{y}in)" for x, y in points
                )
                edges.append(
                    f"  \\draw[->] plot[smooth] coordinates {{{coordinates}}};"
                )
                label_position = 4 + 2 * point_count
                if len(fields) - label_position > 2:
                    label, x, y = fields[label_position : label_position + 3]
                    labels.append(
                        "  \\node[fill=white, inner sep=1pt] "
                        f"at ({x}in,{y}in) {{{_latex_escape(label)}}};"
                    )

        commands = [r"\begin{tikzpicture}[>=stealth]"]
        commands.extend(edges)
        commands.extend(labels)
        start_x, start_y, _ = positions["__start__"]
        commands.append(
            f"  \\coordinate (__start__) at ({start_x}in,{start_y}in);"
        )

        finals = (
            {self.final_state} if isinstance(self, GNFA) else self.final_states
        )
        for index, state in enumerate(self._diagram_states()):
            identifier = f"n{index}"
            x, y, width = positions[identifier]
            double = ", double" if state in finals else ""
            commands.append(
                f"  \\node[draw, circle{double}, minimum size={width}in, "
                f"inner sep=0pt] ({identifier}) at ({x}in,{y}in) "
                f"{{{_latex_escape(str(state))}}};"
            )

        commands.append(r"\end{tikzpicture}")
        return "\n".join(commands) + "\n"
