from __future__ import annotations

import numpy as np

__all__ = ["psi", "Theta", "feedback", "saturated_minimizer", "logistic_profile",
           "critical_slope"]


def _log_psi(h):
    h = np.asarray(h, dtype=float)
    out = np.full_like(h, -np.inf)
    ok = h < 1.0
    out[ok] = (1.0 + 1.0 / (1.0 - h[ok])) * np.log1p(-h[ok])
    return out


def psi(h):
    return np.exp(_log_psi(h))


def Theta(h, zeta, k):
    return -np.expm1(_log_psi(h) - k * np.asarray(zeta, dtype=float))


def saturated_minimizer(b, r_minus, r_plus):
    b = np.asarray(b, dtype=float)
    return np.where(b > 0, -r_minus, np.where(b < 0, r_plus, 0.0)) * np.ones_like(b)


def feedback(a, b, r_minus, r_plus, k=1.0, m=2.0, u0=0.0, return_parts=False):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    shape = np.broadcast(a, b, np.asarray(u0), np.asarray(r_minus), np.asarray(r_plus)).shape
    a = np.broadcast_to(a, shape).astype(float)
    b = np.broadcast_to(b, shape).astype(float)
    u0 = np.broadcast_to(np.asarray(u0, dtype=float), shape)
    rm = np.broadcast_to(np.asarray(r_minus, dtype=float), shape)
    rp = np.broadcast_to(np.asarray(r_plus, dtype=float), shape)

    rho = np.where(b > 0, rm + u0, np.where(b < 0, rp - u0, 0.0))
    mu = np.abs(b) * rho
    act = mu > 0.0
    res = a + b * u0
    h = np.zeros(shape)
    h[act] = np.maximum(res[act], 0.0) / mu[act]
    u = np.array(u0, dtype=float, copy=True)
    zeta = np.abs(b[act]) ** m * rho[act]
    u[act] = u0[act] - rho[act] * np.sign(b[act]) * Theta(h[act], zeta, k)
    if return_parts:
        return u, h
    return u


def logistic_profile(t, r_minus, r_plus):
    t = np.asarray(t, dtype=float)
    c = 1.0 / r_minus + 1.0 / r_plus
    exponent = -np.abs(c * t)
    e = np.exp(exponent)
    numerator = -r_minus * r_plus * np.expm1(exponent)
    pos = numerator / (r_minus + r_plus * e)
    neg = -numerator / (r_minus * e + r_plus)
    return np.where(t >= 0, pos, neg)


def critical_slope(P, A, g0):
    P = np.asarray(P, float); A = np.asarray(A, float); g0 = np.asarray(g0, float)
    M = 0.5 * (P @ A + A.T @ P)
    c = P @ g0
    if np.linalg.eigvalsh(M).max() <= 0.0:
        return 0.0
    return 1.0 / float(c @ np.linalg.solve(M, c))
