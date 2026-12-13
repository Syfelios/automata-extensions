"""Animation HTML d'une exécution de DFA ou de NFA."""

import json
import re
from uuid import uuid4

from automata.base.exceptions import RejectionException
from automata.fa.dfa import DFA
from automata.fa.nfa import NFA


class AnimationMixin:
    """Présente les configurations successives sur le graphe de l'automate."""

    def animate(self, word: str) -> str:
        """Retourne un fragment HTML interactif montrant la lecture de ``word``.

        Les états actifs sont colorés après chaque préfixe, y compris dans
        les exécutions rejetées. Le graphe SVG est produit par Graphviz.

        Raises
        ------
        TypeError
            Si l'automate n'est pas un DFA/NFA ou si ``word`` n'est pas str.
        ValueError
            Si le mot contient une lettre hors de l'alphabet.
        RuntimeError
            Si l'exécutable Graphviz est indisponible.

        Complexity
        ----------
        O(|word| · (|Q| + |E|)) au plus pour les configurations NFA,
        hors rendu Graphviz du graphe.
        """
        if not isinstance(self, (DFA, NFA)):
            raise TypeError("animate() exige un DFA ou un NFA")
        if not isinstance(word, str):
            raise TypeError("Le mot doit être une chaîne")
        if any(symbol not in self.input_symbols for symbol in word):
            raise ValueError("Le mot contient une lettre hors de l'alphabet")

        states = self._diagram_states()
        identifiers = {state: f"n{index}" for index, state in enumerate(states)}
        iterator = (
            self.read_input_stepwise(word, ignore_rejection=True)
            if isinstance(self, DFA)
            else self.read_input_stepwise(word)
        )
        configurations = []
        try:
            for configuration in iterator:
                if isinstance(self, DFA):
                    active = frozenset() if configuration is None else frozenset({configuration})
                else:
                    active = frozenset(configuration)
                configurations.append(active)
        except RejectionException:
            # NFA.read_input_stepwise lève après avoir livré la dernière étape.
            pass

        frames = [
            {
                "prefix": word[:index],
                "active": [identifiers[state] for state in states if state in active],
                "names": [str(state) for state in states if state in active],
                "accepting": bool(active & self.final_states),
            }
            for index, active in enumerate(configurations)
        ]
        if len(frames) != len(word) + 1:
            raise RuntimeError("Trace d'exécution incomplète")

        svg = self.to_svg()
        svg = re.sub(r"<\?xml[^>]*\?>", "", svg)
        svg = re.sub(r"<!DOCTYPE[^>]*>", "", svg, flags=re.DOTALL)
        element_id = f"automata-animation-{uuid4().hex}"
        data = json.dumps(frames, ensure_ascii=False).replace("<", "\\u003c")
        finals = json.dumps(
            [identifiers[state] for state in states if state in self.final_states]
        )
        return f"""<div id="{element_id}" class="automata-animation">
<div><button type="button" data-prev>Précédent</button>
<button type="button" data-next>Suivant</button>
<span data-status aria-live="polite"></span></div>
{svg}
</div>
<script>
(() => {{
  const root = document.getElementById({json.dumps(element_id)});
  const frames = {data};
  const finals = new Set({finals});
  let step = 0;
  function show() {{
    const frame = frames[step];
    const active = new Set(frame.active);
    for (const node of root.querySelectorAll('g.node')) {{
      const name = node.querySelector('title')?.textContent;
      const shape = node.querySelector('ellipse, polygon');
      if (!shape) continue;
      shape.style.fill = active.has(name)
        ? (finals.has(name) ? '#a6e7a6' : '#ffdc79') : 'white';
    }}
    root.querySelector('[data-status]').textContent =
      `Étape ${{step}}/${{frames.length - 1}} ; préfixe «${{frame.prefix}}» ; ` +
      `états : ${{frame.names.join(', ') || '∅'}} ; ` +
      (frame.accepting ? 'acceptant' : 'non acceptant');
    root.querySelector('[data-prev]').disabled = step === 0;
    root.querySelector('[data-next]').disabled = step === frames.length - 1;
  }}
  root.querySelector('[data-prev]').onclick = () => {{ step--; show(); }};
  root.querySelector('[data-next]').onclick = () => {{ step++; show(); }};
  show();
}})();
</script>"""
