"""Build portable English HTML pages from the same arrays as the five films."""
import argparse
import base64
import json
import tempfile
from pathlib import Path

import numpy as np

from dynamics import (EQUILIBRIA, GAINS, HERE, Pendulum, SAMPLES, SCALAR_START,
                      hpa_initial, load)

ASSETS = HERE / "interactive"
PAGES = {
    "pendulum": ("pendulum.html", "The inverted pendulum", "§ 7.3", "Bounded feedback"),
    "hpa": ("hpa.html", "The HPA axis model", "§ 7.4", "Bounded feedback"),
    "circle": ("circle.html", "Attraction to a circle", "§ 7.2", "One-sided input"),
    "scalar": ("scalar.html", "A scalar system", "§ 7.1", "One-sided input"),
    "corners": ("corners.html", "A corner near the origin", "Remark 5.7(iv)", "Differentiability"),
}


DURATIONS = {"pendulum": 31, "hpa": 30, "circle": 27, "scalar": 23, "corners": 18}
REPOSITORY = "https://github.com/Nonlinear-Control-Systems/bounded-clf-feedback"


def with_player(html):
    """Add the same on-demand player and repository link to every page."""
    return (html.replace("@@PLAYER@@", (ASSETS / "player.html.in").read_text(encoding="utf-8"))
            .replace("@@STYLE@@", (ASSETS / "player.css").read_text(encoding="utf-8"))
            .replace("@@REPO@@", REPOSITORY))


def pack(scene, data):
    meta = {}
    if scene == "corners":
        grid = data["p"]
        assert np.all(np.diff(grid) < 0) and 0 < grid[-1] < grid[0] < .5
        return grid, meta
    curves = data["traces"]
    if scene in ("pendulum", "hpa"):
        pend = scene == "pendulum"
        count, horizon = (4001, 20) if pend else (3001, 30)
        starts = Pendulum.initial_states if pend else hpa_initial()
        laws, dim = (3, 4) if pend else (4, 5)
        if curves.shape != (len(starts), laws, dim, count):
            raise ValueError("Unexpected grid dimensions")
        np.testing.assert_allclose(curves[:, :, :-2, 0],
                                   np.repeat(np.asarray(starts)[:, None], laws, axis=1))
        if not pend:
            meta["eq"] = EQUILIBRIA.tolist()
    elif scene == "circle":
        count, horizon = 4001, 60
        np.testing.assert_allclose(curves[:, :2, 0], SAMPLES)
        curves = curves[None]
    elif scene == "scalar":
        count, horizon = 3001, 15
        meta["gains"] = GAINS
        # The four feedbacks vanish identically on the negative half-line.
        branch = np.stack((data["negative"], np.zeros(count)))
        curves = np.stack((curves, np.repeat(branch[None], len(GAINS), axis=0)))
        np.testing.assert_allclose(curves[:, 0, 0, 0], SCALAR_START)
    np.testing.assert_allclose(data["t"], np.linspace(0, horizon, count))
    meta.update(horizon=horizon, shape=curves.shape)
    return curves, meta


def build(cache, dest, scene="pendulum"):
    values, meta = pack(scene, load(scene, cache))
    if not np.all(np.isfinite(values)):
        raise ValueError("The numerical data contain a nonfinite value")
    payload = base64.b64encode(values.astype("<f8").tobytes()).decode("ascii")
    _, title, section, topic = PAGES[scene]
    script = (ASSETS / (scene + ".js")).read_text(encoding="utf-8")
    if scene == "hpa":
        script = (ASSETS / "hpa-portrait.js").read_text(encoding="utf-8") + "\n" + script
    pieces = {
        "TITLE": title, "DURATION": str(DURATIONS[scene]), "SECTION": section, "TOPIC": topic, "SCENE": scene,
        "META": json.dumps(meta, ensure_ascii=False, separators=(",", ":")),
        "DATA": payload, "CODE": script,
        "ENGINE": (ASSETS / "common.js").read_text(encoding="utf-8"),
        "DIAL": (ASSETS / "pendulum.svg.in").read_text(encoding="utf-8") if scene == "pendulum" else "",
    }
    html = with_player((HERE / "panel.html.in").read_text(encoding="utf-8"))
    for key, value in pieces.items():
        marker = "@@" + key + "@@"
        if marker not in html:
            raise ValueError(f"Missing template field {marker}")
        html = html.replace(marker, value)
    if "@@" in html:
        raise ValueError("Unfilled template field")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding="utf-8")
    print(dest.name, values.size, "values", flush=True)


def gallery(cache, dest):
    """Draw the collection's thumbnails from the same data used by the pages."""
    from examples import Scalar

    blue, orange, mint, lilac, gold = "#61d7ff", "#ffbd77", "#68ebc4", "#d8b4ff", "#ffda86"
    palette = (blue, orange, mint, lilac)

    def curve(x, y, color, width=2, dash="none"):
        path = "M" + "L".join(f"{a:.2f} {b:.2f}" for a, b in zip(x, y))
        return f'<path d="{path}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}" fill="none"/>'

    def dot(x, y, color, size=4):
        return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{size}" fill="{color}" stroke="#112b40" stroke-width="1.2"/>'

    def grid():
        return "".join(curve([x,x], [12,108], "#315167", 1) for x in range(30,271,40)) + "".join(
            curve([20,280], [y,y], "#315167", 1) for y in (20, 60, 100))

    dial = (ASSETS / "pendulum.svg.in").read_text(encoding="utf-8")
    ticks = []
    for j in range(-40,41):
        theta = np.deg2rad(j)
        r = np.array([244, 250 if j%5 else 257])
        ticks.append(curve(-r*np.sin(theta), -r*np.cos(theta), "#98b8cc", 1))
    ticks.append(curve([0,0], [-240,-32], "#91aec0", 1, "4 6"))
    dial = dial.replace('<g id="dial"></g>', "".join(ticks))
    p = load("pendulum", cache)["traces"][-1,0]
    angle = -np.rad2deg(p[0,145])
    dial = dial.replace('id="arm"', f'id="arm" transform="rotate({angle:.6f})"')
    hpa = grid()
    h = load("hpa", cache)["traces"]
    for j, k in ((0,3),(1,3),(0,1),(0,0)):
        x3 = h[j,k,2,::15] + EQUILIBRIA[1,2]
        y = 104 - 69*(x3-.46)
        hpa += curve(np.linspace(20,280,len(y)), y, palette[k], 2.4, "4 4" if k==3 else "none")
        hpa += dot(280, y[-1], palette[k])
    circle = ""
    for radius in (0.5,1,1.5,2):
        color = gold if radius == 1 else "#45657b"
        circle += f'<circle cx="150" cy="60" r="{radius*31}" stroke="{color}" fill="none"/>'
    for j, trace in enumerate(load("circle", cache)["traces"]):
        x, y = trace[:2,:372:2]
        x, y = 150+31*x, 60-31*y
        circle += curve(x, y, palette[j]) + dot(x[-1],y[-1],palette[j])
    scalar = grid()
    x = np.linspace(-.6,1.6,121)
    for j,(k,m) in enumerate(GAINS):
        scalar += curve(20+(x+.6)*118,100-78*Scalar.u_closed_form(x,k,m),palette[j])
    x = np.linspace(-.5,.5,161)
    corners = grid()+curve(150+244*x,60-171*x*x,blue)+curve(150+244*x,60+171*x*x,blue)
    corners += curve([235.4,235.4],[10,110],gold,1.5,"4 4")+dot(235.4,60-171*.35**2,gold,5)
    html = with_player((ASSETS / "index.html.in").read_text(encoding="utf-8"))
    film_links = []
    for scene, (_, title, _, _) in PAGES.items():
        duration = DURATIONS[scene]
        film_links.append(
            f'<a href="media/{scene}.mp4" data-film="{scene}" data-title="{title}" '
            f'data-duration="{duration}"><span class="play" aria-hidden="true"></span>'
            f'<span>{title}</span><span class="seconds">{duration} s</span></a>'
        )
    html = html.replace("@@VIDEOS@@", "\n".join(film_links))
    for name, data in zip(("DIAL", "HPA", "CIRCLE", "SCALAR", "CORNERS"),(dial,hpa,circle,scalar,corners)):
        html = html.replace("@@" + name + "@@", data)
    dest.write_text(html, encoding="utf-8")



def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("scene", choices=(*PAGES, "all"), default=None, nargs="?")
    cli.add_argument("--cache", type=Path)
    where = cli.add_mutually_exclusive_group()
    where.add_argument("--out", type=Path, help="Single file. Defaults to the pendulum if no scene is given.")
    where.add_argument("--dir", type=Path, default=HERE.parent / "docs", help="Output directory for interactive pages")
    args = cli.parse_args()
    if args.out is not None and args.scene == "all":
        cli.error("Use --dir to generate all pages")
    scene = args.scene or ("pendulum" if args.out else "all")
    with tempfile.TemporaryDirectory() as tmp:
        cache = args.cache or Path(tmp)
        for name in PAGES if scene == "all" else [scene]:
            build(cache, args.out or args.dir / PAGES[name][0], name)
        if scene == "all":
            gallery(cache, args.dir / "index.html")


if __name__ == "__main__":
    main()
