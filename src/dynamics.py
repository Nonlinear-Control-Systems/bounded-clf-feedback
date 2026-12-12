"""Compute trajectories, sample the feedback laws and check the numerical comparisons."""
import csv
import hashlib
from pathlib import Path

import numpy as np

from clf_family import feedback
from examples import Circle, HPA, Pendulum, Scalar, simulate

HERE = Path(__file__).resolve().parent
LAWS = ("recentred", "basic", "nominal")
GAINS = ((0.5, 2), (1, 2), (4, 2), (1, 1))
SAMPLES = [(0.2, 0.0), (2.5, 0.0), (0.0, -1.7)]
SCALAR_START = (1.8, -0.5)
EQUILIBRIA = np.array(HPA.equilibria())
E2 = EQUILIBRIA[1]


def check(condition, msg):
    if not np.all(condition):
        raise ArithmeticError(msg)


def corners(x, y):
    return feedback(x**4 - y**2, x, 1.0, 1.0, k=1.0, m=2.0)


def hpa_initial():
    vals, vectors = np.linalg.eig(HPA.jacobian(E2))
    vec = vectors[:, np.argmax(vals.real)].real
    direction = vec * np.sign(vec[0]) / np.linalg.norm(vec)
    return (0.15 * direction, -0.15 * direction, (0.09, -0.09, 0.18))


def controlled(system):
    pend = system == "pendulum"
    model = Pendulum if pend else HPA
    states = model.initial_states if pend else hpa_initial()
    horizon, n = (20, 4001) if pend else (30, 3001)
    options = {} if pend else {"E2": E2}
    field = Pendulum.rhs if pend else lambda y, u: HPA.f(y, E2) + HPA.g * u
    laws = [lambda y: model.u(y, **options),
            lambda y: model.u(y, recentred=False, **options), model.u0]
    if not pend:
        laws.append(lambda y: 0.0)
    data = []
    for y0 in states:
        traces = []
        for i, control in enumerate(laws):
            time, y, u = simulate(field, control, y0, horizon, n=n)
            V = model.V(y)
            check(np.isfinite(y), "Nonfinite trajectory")
            check((u >= -model.r_minus) & (u <= model.r_plus), "Input outside U")
            if i < 2:
                check(V.max() <= model.c_level + 1e-14, "Left the sublevel")
                check(np.diff(V) <= 1e-14, "Positive sampled Lyapunov increment")
            if i == 3:
                check(V[-1] > model.c_level, "Open-loop state in K")
                check(np.linalg.norm((E2 + y[:, -1]) - EQUILIBRIA[[0, 2]], axis=1).min()
                      < 0.01, "Unexpected open-loop endpoint")
            traces.append(np.vstack((y, u, V)))
        data.append(traces)
    return {"t": time, "traces": np.array(data)}


def circle():
    data = []
    for x0 in SAMPLES:
        time, y, u = simulate(Circle.rhs, Circle.u, x0, 60.0, n=4001)
        radius = np.hypot(*y)
        check(np.diff(abs(radius - 1)) <= 1e-12, "Radial distance grew")
        check((u >= 0) & (u <= 1), "Input outside [0,1]")
        check(abs(np.unwrap(np.arctan2(y[1], y[0])) - np.arctan2(x0[1], x0[0]) - time)
              < 1e-9, "Angular phase inconsistent")
        data.append(np.vstack((y, u, radius)))
    return {"t": time, "traces": np.array(data)}


def scalar():
    data = []
    for k, m in GAINS:
        time, y, u = simulate(lambda x, v: x**2 / (1+x**2) - v,
                              lambda x: Scalar.u(x[0], k, m), SCALAR_START[:1], 15, n=3001)
        check(np.diff(abs(y[0])) < 0, "Scalar trajectory increasing")
        check(abs(u - Scalar.u_closed_form(y[0], k, m)) < 1e-12, "Closed form")
        data.append(np.vstack((y, u)))
    _, z, v = simulate(lambda x, u: x**2 / (1+x**2) - u, lambda x: Scalar.u(x[0]),
                       SCALAR_START[1:], 15, n=3001)
    check((v == 0) & (z[0] < 0), "Left branch")
    return {"t": time, "traces": np.array(data), "negative": z[0]}


def example():
    # Both sides of the switching curve. These are controller slices, not orbits.
    p = np.geomspace(0.46, 0.02, 1001)
    h = 1e-6 * p**2
    v = corners(p, p*p)
    check(abs((v - corners(p, p*p-h))/h - 4*p*np.exp(-p*p)) < 2e-6, "Left slope")
    check(abs(v - corners(p, p*p+h)) < 1e-13, "Right slope")
    return {"p": p}


def load(scene, cache=None):
    key = hashlib.sha256(b"".join((HERE / fn).read_bytes()
                         for fn in ("dynamics.py", "examples.py", "clf_family.py"))).hexdigest()[:16]
    if cache is not None:
        fn = Path(cache) / f"{scene}-{key}.npz"
        if fn.is_file():
            with np.load(fn, allow_pickle=False) as f:
                return dict(f)
    if scene in ("pendulum", "hpa"):
        data = controlled(scene)
    else:
        data = {"circle": circle, "scalar": scalar, "corners": example}[scene]()
    if cache is not None:
        fn.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(fn, **data)
    return data


def table(scene, data):
    pend = scene == "pendulum"
    T, t1, t2 = (20, 6, 10) if pend else (15, 10, 15)
    a, b, j = np.searchsorted(data["t"], [t1, t2, T])
    out = []
    for i, item in enumerate(data["traces"]):
        for name, curve in zip(LAWS, item):
            v = curve[-1]
            norm = np.linalg.norm(curve[:-2, j])
            rate = np.log(v[a]/v[b])/(2*(t2-t1))
            out.append([scene, i+1, name, T, norm, t1, t2, rate,
                        v.max(), data["t"][v.argmax()], curve[-2].min(), curve[-2].max()])
    return out


def validate(output, cache):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in ("pendulum", "hpa", "circle", "scalar", "corners"):
        d = load(name, cache)
        if name in ("pendulum", "hpa"):
            batch = table(name, d)
            rows.extend(batch)
            if name == "pendulum":
                vals = d["traces"][-1, 2, -1]
                check(round(vals.max(), 5) == 0.08395 and d["t"][vals.argmax()] == 0.725,
                      "Nominal peak")
                a, b = Pendulum.ab(Pendulum.comparison_state)
                check(np.allclose(a + b*d["traces"][-1, [0, 2], -2, 0],
                                  [-0.0090556, 0.0100694], atol=5e-8), "Derivatives")
                targets = [(-8, .89, 11.25, .842, .897), (-3, 1.14, 2.96, .230, .233),
                           (-8, .99, 16.23, .832, .894)]
            else:
                targets = [(-7, 2.84, 7.27, .782, .782), (-2, 7.06, 7.91, .039, .044),
                           (-7, 2.84, 7.27, .782, .782)]
            for law, (e, nl, nh, rl, rh) in zip(LAWS, targets):
                norm, rate = np.array([(r[4], r[7]) for r in batch if r[2] == law]).T
                observed = (round(norm.min()/10**e, 2), round(norm.max()/10**e, 2),
                            round(rate.min(), 3), round(rate.max(), 3))
                check(observed == (nl, nh, rl, rh), f"Table 1 mismatch {name} {law} {observed}")
        print(name, "OK", flush=True)
    with (output/"table1.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["model","start","feedback","T","norm_at_T","t1","t2","rate",
                         "max_V","t_at_max_V","min_u","max_u"])
        writer.writerows(rows)
