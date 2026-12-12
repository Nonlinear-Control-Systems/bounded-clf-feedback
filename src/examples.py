from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from clf_family import feedback, logistic_profile


def simulate(rhs, control, y0, horizon, n=4001):
    times = np.linspace(0.0, horizon, n)
    sol = solve_ivp(lambda t, y: rhs(y, float(control(y))), (0.0, horizon), y0,
                    t_eval=times, method="DOP853", rtol=1e-11, atol=1e-13, max_step=0.02)
    if not sol.success:
        raise RuntimeError(sol.message)
    inputs = np.broadcast_to(control(sol.y), times.shape)
    return times, sol.y, inputs


class Scalar:
    r_minus, r_plus = 0.0, 1.0

    @staticmethod
    def phi(x):
        return np.asarray(x, float) ** 2

    @classmethod
    def ab(cls, x):
        x = np.asarray(x, float)
        p = cls.phi(x)
        return x * p / (1.0 + p), -x

    @classmethod
    def u(cls, x, k=1.0, m=2.0):
        a, b = cls.ab(x)
        return feedback(a, b, cls.r_minus, cls.r_plus, k=k, m=m)

    @classmethod
    def u_closed_form(cls, x, k=1.0, m=2.0):
        x = np.asarray(x, float)
        xp = np.maximum(x, 0.0)
        p = cls.phi(xp)
        return -np.expm1(-k * xp ** m - (2.0 + p) * np.log1p(p))


class Circle:
    r_minus, r_plus = 0.0, 1.0
    r0 = 1.0

    @classmethod
    def ab(cls, x):
        rho = np.hypot(x[0], x[1])
        s = rho - cls.r0
        return rho * s ** 3 / (1.0 + s ** 2), -rho * s

    @classmethod
    def u(cls, x, k=1.0, m=2.0):
        a, b = cls.ab(x)
        return feedback(a, b, cls.r_minus, cls.r_plus, k=k, m=m)

    @classmethod
    def u_closed_form(cls, s, k=1.0, m=2.0):
        s = np.asarray(s, float)
        sp = np.maximum(s, 0.0)
        return -np.expm1(-k * (sp * (sp + cls.r0)) ** m
                         - (2.0 + sp ** 2) * np.log1p(sp ** 2))

    @classmethod
    def rhs(cls, x, u):
        rho = np.hypot(x[0], x[1])
        gam = (rho - cls.r0) ** 2 / (1.0 + (rho - cls.r0) ** 2)
        return np.array([gam * x[0] - x[1] - x[0] * u, x[0] + gam * x[1] - x[1] * u])


class Pendulum:
    P = np.array([[2.0, 1.0], [1.0, 1.0]])
    A = np.array([[0.0, 1.0], [1.0, 0.0]])
    g = np.array([0.0, 1.0])
    r_minus, r_plus = 0.5, 1.0
    c_level = 0.08
    c_open = 0.085
    kappa = 2.0
    comparison_state = (0.10, 0.28)
    initial_states = ((0.25, 0.05), (-0.20, 0.54), (0.30, -0.55),
                      (-0.22, -0.10), comparison_state)

    @classmethod
    def V(cls, y):
        return 0.5 * (y[0] ** 2 + (y[0] + y[1]) ** 2)

    @classmethod
    def ab(cls, y):
        y1, y2 = y[0], y[1]
        b = y1 + y2
        a = y1 ** 2 + 3.0 * y1 * y2 + y2 ** 2 + (np.sin(y1) - y1) * b
        return a, b

    @classmethod
    def Q(cls, y):
        return y[0] ** 2 + 3.0 * y[0] * y[1] + y[1] ** 2

    @classmethod
    def u0(cls, y, kappa=None):
        kappa = cls.kappa if kappa is None else kappa
        _, b = cls.ab(y)
        return logistic_profile(-kappa * b, cls.r_minus, cls.r_plus)

    @classmethod
    def u(cls, y, k=1.0, m=2.0, recentred=True, kappa=None):
        a, b = cls.ab(y)
        u0 = cls.u0(y, kappa) if recentred else 0.0
        return feedback(a, b, cls.r_minus, cls.r_plus, k=k, m=m, u0=u0)

    @staticmethod
    def rhs(y, u):
        return np.array([y[1], np.sin(y[0]) + u])


class HPA:
    P = np.diag([1.0, 1.0, 0.25])
    g = np.array([0.0, 0.0, 1.0])
    r_minus = r_plus = 2.0
    c_level = 0.015
    c_open = 0.0151
    kappa = 20.0
    c464 = 0.464

    @classmethod
    def H(cls, s):
        return 1.0 + 4.0 * s ** 5 / (1.0 + s ** 5) - s ** 5 / (s ** 5 + cls.c464 ** 5)

    @staticmethod
    def G(s):
        return 1.0 - 0.5 * s ** 5 / (1.0 + s ** 5)

    @classmethod
    def field(cls, x):
        return np.array([cls.H(x[2]) - 4.79 * x[0],
                         cls.G(x[2]) * x[0] - 0.964 * x[1],
                         x[1] - 0.251 * x[2]])

    @classmethod
    def equilibria(cls):
        F = lambda s: cls.G(s) * cls.H(s) / 4.79 - 0.964 * 0.251 * s
        roots = [brentq(F, lo, hi, xtol=1e-15, rtol=1e-15)
                 for lo, hi in ((0.3, 0.6), (0.6, 1.0), (1.0, 3.0))]
        return [np.array([cls.H(s) / 4.79, 0.251 * s, s]) for s in roots]

    @classmethod
    def E2(cls):
        return cls.equilibria()[1]

    @classmethod
    def f(cls, y, E2=None):
        E2 = cls.E2() if E2 is None else E2
        x = [E2[0] + y[0], E2[1] + y[1], E2[2] + y[2]]
        return cls.field(x)

    @classmethod
    def V(cls, y):
        return 0.5 * (y[0] ** 2 + y[1] ** 2 + 0.25 * y[2] ** 2)

    @classmethod
    def ab(cls, y, E2=None):
        fy = cls.f(y, E2)
        return y[0] * fy[0] + y[1] * fy[1] + 0.25 * y[2] * fy[2], 0.25 * y[2]

    @classmethod
    def jacobian(cls, E2=None):
        E2 = cls.E2() if E2 is None else E2
        s = E2[2]
        dH = 20.0 * s ** 4 / (1.0 + s ** 5) ** 2 \
            - 5.0 * s ** 4 * cls.c464 ** 5 / (s ** 5 + cls.c464 ** 5) ** 2
        dG = -2.5 * s ** 4 / (1.0 + s ** 5) ** 2
        return np.array([[-4.79, 0.0, dH],
                         [cls.G(s), -0.964, dG * E2[0]],
                         [0.0, 1.0, -0.251]])

    @classmethod
    def u0(cls, y, kappa=None):
        kappa = cls.kappa if kappa is None else kappa
        return logistic_profile(-kappa * 0.25 * y[2], cls.r_minus, cls.r_plus)

    @classmethod
    def u(cls, y, k=1.0, m=2.0, recentred=True, kappa=None, E2=None):
        a, b = cls.ab(y, E2)
        u0 = cls.u0(y, kappa) if recentred else 0.0
        return feedback(a, b, cls.r_minus, cls.r_plus, k=k, m=m, u0=u0)
