import os
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from clf_family import saturated_minimizer
from examples import Scalar, Pendulum, HPA, simulate

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "docs", "figures")
os.makedirs(OUT, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif", "mathtext.fontset": "cm", "font.size": 9,
    "axes.labelsize": 9, "axes.titlesize": 9, "legend.fontsize": 7.5,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "lines.linewidth": 1.3,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "0.9", "grid.linewidth": 0.6,
    "legend.frameon": False, "pdf.fonttype": 42, "savefig.bbox": "tight",
})
BLUE, VERM, GREEN, PURPLE, ORANGE, GREY = (
    "#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "0.45")
PLOT_STYLE = {"basic": {"color": VERM, "ls": "--", "lw": 1.4},
              "recentred": {"color": BLUE, "ls": "-", "lw": 2.0},
              "nominal": {"color": GREEN, "ls": "-.", "lw": 1.1},
              "open loop": {"color": GREY, "ls": ":", "lw": 1.1}}


def save_figure(fig, filename):
    fig.savefig(os.path.join(OUT, filename), metadata={"CreationDate": None})
    plt.close(fig)


def panel_label(ax, s):
    ax.text(0.0, 1.03, s, transform=ax.transAxes, fontsize=9, fontweight="bold",
            va="bottom", ha="left")


def fig_scalar():
    x = np.linspace(-0.6, 2.2, 2801)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.6, 2.6))
    cases = [(0.5, 2.0, BLUE, "-"), (1.0, 2.0, VERM, "-"), (4.0, 2.0, GREEN, "-"),
             (1.0, 1.0, GREY, "--")]
    ax1.plot(x, saturated_minimizer(-x, 0.0, 1.0), color="k", lw=0.9, ls=":",
             label=r"$u_{\mathrm{op}}$")
    for k, m, col, ls in cases:
        u = Scalar.u_closed_form(x, k=k, m=m)
        lab = r"$m=%d,\ k=%g$" % (m, k)
        ax1.plot(x, u, color=col, ls=ls, label=lab)
        du = np.gradient(u, x)
        if m == 1.0:
            du[np.abs(x) < 2 * (x[1] - x[0])] = np.nan
        ax2.plot(x, du, color=col, ls=ls, label=lab)
    ax1.set_xlabel(r"$x$"); ax1.set_ylabel(r"$u_k(x)$")
    ax2.set_xlabel(r"$x$"); ax2.set_ylabel(r"$u_k'(x)$")
    ax1.legend(loc="lower right"); ax2.legend(loc="upper right")
    panel_label(ax1, "(a)"); panel_label(ax2, "(b)")
    fig.tight_layout()
    save_figure(fig, "fig_scalar.pdf")


def fig_pendulum():
    Pn = Pendulum
    fig, axs = plt.subplots(2, 2, figsize=(6.6, 5.4))
    ax = axs[0, 0]
    g1 = np.linspace(-0.45, 0.45, 901)
    g2 = np.linspace(-0.85, 0.85, 901)
    Y1, Y2 = np.meshgrid(g1, g2)
    a, b = Pn.ab([Y1, Y2])
    Vv = Pn.V([Y1, Y2])
    res = np.where(Vv <= Pn.c_level, a + b * Pn.u0([Y1, Y2]), np.nan)
    ax.contourf(Y1, Y2, res, levels=[0.0, 1.0], colors=[ORANGE], alpha=0.55)
    ax.contour(Y1, Y2, Vv, levels=[Pn.c_level], colors="k", linewidths=0.9)
    ax.plot(g1, -g1, color=GREY, lw=0.8, ls="-.")
    for y0 in Pn.initial_states[:-1]:
        _, Y, _ = simulate(Pn.rhs, Pn.u, y0, 20.0)
        ax.plot(Y[0], Y[1], color="0.70", lw=0.9)
        ax.plot(*y0, "o", color="0.55", ms=2.5)

    axV, axU = axs[1, 0], axs[1, 1]
    laws = (("recentred", Pn.u), ("basic", lambda y: Pn.u(y, recentred=False)),
            ("nominal", Pn.u0))
    for name, control in laws:
        ts, Y, U = simulate(Pn.rhs, control, Pn.comparison_state, 20.0)
        ax.plot(Y[0], Y[1], **PLOT_STYLE[name])
        axV.plot(ts, Pn.V(Y), **PLOT_STYLE[name])
        axU.plot(ts, U, **PLOT_STYLE[name])
    ax.plot(*Pn.comparison_state, marker="s", color="black", ms=4, ls="")
    ax.plot(0, 0, "k+", ms=6)
    ax.set_xlim(-0.45, 0.45); ax.set_ylim(-0.85, 0.85)
    ax.set_xlabel(r"$y_1$"); ax.set_ylabel(r"$y_2$")
    panel_label(ax, "(a)")

    ax = axs[0, 1]
    th = np.linspace(0.0, 2 * np.pi, 2001)
    d = np.vstack([np.cos(th), np.sin(th)])
    eps = 1e-4
    ub = Pn.u(eps * d, recentred=False) / eps
    ur = Pn.u(eps * d) / eps
    ax.plot(th, ub, **PLOT_STYLE["basic"])
    ax.plot(th, ur, **PLOT_STYLE["recentred"])
    ax.set_xticks([0, np.pi / 2, np.pi, 3 * np.pi / 2, 2 * np.pi])
    ax.set_xticklabels(["0", r"$\pi/2$", r"$\pi$", r"$3\pi/2$", r"$2\pi$"])
    ax.set_xlabel(r"$\theta$"); ax.set_ylabel(r"$u(\varepsilon d(\theta))/\varepsilon$")
    panel_label(ax, "(b)")

    axV.axhline(Pn.c_level, color="0.25", lw=0.8, ls=":")
    axV.text(1.94, Pn.c_level + 0.0018, r"$V=0.08$", ha="right", fontsize=8)
    axV.set_xlim(0.0, 2.0); axV.set_ylim(0.0, 0.09)
    axV.set_xlabel(r"$t$"); axV.set_ylabel(r"$V(y(t))$")
    axU.axhline(-Pn.r_minus, color="k", lw=0.8, ls=":")
    axU.axhline(Pn.r_plus, color="k", lw=0.8, ls=":")
    axU.set_xlim(0, 8); axU.set_ylim(-0.58, 1.08)
    axU.set_xlabel(r"$t$"); axU.set_ylabel(r"$u(y(t))$")
    handles = [Line2D([], [], label=name, **PLOT_STYLE[name]) for name, _ in laws]
    fig.legend(handles=handles, loc="upper center", ncol=3)
    panel_label(axV, "(c)"); panel_label(axU, "(d)")
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.95))
    save_figure(fig, "fig_pendulum.pdf")


def fig_hpa():
    Hp = HPA
    E1, E2, E3 = Hp.equilibria()
    w, vec = np.linalg.eig(Hp.jacobian(E2))
    vu = vec[:, np.argmax(w.real)].real
    vu = vu / np.linalg.norm(vu) * np.sign(vu[0])
    ics = [0.15 * vu, -0.15 * vu, np.array([0.09, -0.09, 0.18])]
    T = 30.0
    rhs = lambda y, u: Hp.f(y, E2) + Hp.g * u
    fig, axs = plt.subplots(2, 2, figsize=(6.6, 5.2))
    axX, axU, axV, axP = axs[0, 0], axs[0, 1], axs[1, 0], axs[1, 1]
    th = np.linspace(0, 2 * np.pi, 400)
    axP.plot(E2[0] + np.sqrt(2 * Hp.c_level) * np.cos(th),
             E2[2] + np.sqrt(8 * Hp.c_level) * np.sin(th), color="k", lw=0.9)
    laws = (("recentred", lambda y: Hp.u(y, E2=E2)),
            ("basic", lambda y: Hp.u(y, recentred=False, E2=E2)),
            ("nominal", Hp.u0), ("open loop", lambda y: 0.0))
    for y0, marker in zip(ics, ("o", "^", "s")):
        for name, control in laws:
            ts, Y, U = simulate(rhs, control, y0, T, n=3001)
            style = PLOT_STYLE[name]
            axX.plot(ts, Y[2] + E2[2], **style)
            if name != "open loop":
                axU.plot(ts, U, **style)
                axV.semilogy(ts, Hp.V(Y), **style)
                axP.plot(Y[0] + E2[0], Y[2] + E2[2], **style)
        axP.plot(y0[0] + E2[0], y0[2] + E2[2], marker=marker, color="black", ms=3.5)
    axX.axhline(E2[2], color="k", lw=0.6)
    axX.set_ylim(0.3, 1.9)
    axX.set_xlabel(r"$t$"); axX.set_ylabel(r"$x_3(t)$")
    axU.axhline(-Hp.r_minus, color="k", lw=0.8, ls=":")
    axU.axhline(Hp.r_plus, color="k", lw=0.8, ls=":")
    axU.set_xlim(0, 10)
    axU.set_xlabel(r"$t$"); axU.set_ylabel(r"$u(y(t))$")
    axV.set_ylim(1e-24, 0.1)
    axV.set_xlabel(r"$t$"); axV.set_ylabel(r"$V(y(t))$")
    axP.plot(E2[0], E2[2], "k+", ms=6)
    axP.set_xlabel(r"$x_1$"); axP.set_ylabel(r"$x_3$")
    handles = [Line2D([], [], label=name, **PLOT_STYLE[name]) for name, _ in laws]
    fig.legend(handles=handles, loc="upper center", ncol=4)
    for ax, label in zip((axX, axU, axV, axP), ("(a)", "(b)", "(c)", "(d)")):
        panel_label(ax, label)
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.95))
    save_figure(fig, "fig_hpa.pdf")


if __name__ == "__main__":
    fig_scalar()
    fig_pendulum()
    fig_hpa()
    print("Figures written to", os.path.abspath(OUT))
