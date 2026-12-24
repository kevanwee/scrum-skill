import re
import sys
from pathlib import Path

SECONDS_PER_STEP = 0.9
ARCHIFY_DARK_PAGE = "#020617"
GITHUB_DARK_PAGE = "#0d1117"
STEPS = {
    "orchestration": "guide+goal checkplan gate read brief+run verify whole progress",
    "sprint-loop": (
        "select submit pass gaps submit pass start check fix check close "
        "inspect more+adapt improve apply select submit pass start check "
        "close inspect finish"
    ),
    "team": "ask assign",
    "story-life": (
        "write brief finish retry finish pass accept count rerun "
        "retry finish giveup rewrite"
    ),
}


def animate(svg: str, steps: list[str], dot_colour: str) -> str:
    routes = {
        edge: route
        for edge, route in re.findall(
            r'data-edge-id="([^"]+)"[^>]*? d="([^"]+)"', svg
        )
    }
    cycle = len(steps) * SECONDS_PER_STEP
    share = 100 / len(steps)
    dots = "".join(
        f'<path class="step-dot" pathLength="100" d="{routes[edge]}" '
        f'style="animation-delay:{index * SECONDS_PER_STEP:.1f}s"/>'
        for index, step in enumerate(steps)
        for edge in step.split("+")
    )
    style = (
        f".step-dot{{fill:none;stroke:{dot_colour};stroke-width:10;stroke-linecap:round;"
        f"stroke-dasharray:0 200;opacity:0;animation:step-dot {cycle:.1f}s linear infinite}}"
        "@keyframes step-dot{0%{stroke-dashoffset:0;opacity:1}"
        f"{share:.3f}%{{stroke-dashoffset:-100;opacity:1}}"
        f"{share + 0.01:.3f}%,100%{{stroke-dashoffset:-100;opacity:0}}}}"
        "@media (prefers-reduced-motion:reduce){.step-dot{animation:none}}"
    )
    layer = f'<g aria-hidden="true" pointer-events="none"><style>{style}</style>{dots}</g>'
    return re.sub(r"</svg>\s*$", lambda _: layer + "</svg>\n", svg)


if __name__ == "__main__":
    source, target = map(Path, sys.argv[1:3])
    name = target.stem.removesuffix("-dark")
    svg = source.read_text(encoding="utf-8")
    dot_colour = "#0f766e"
    if name != target.stem:
        svg = svg.replace(ARCHIFY_DARK_PAGE, GITHUB_DARK_PAGE)
        dot_colour = "#5eead4"
    target.write_text(
        animate(svg, STEPS[name].split(), dot_colour),
        encoding="utf-8",
        newline="\n",
    )
