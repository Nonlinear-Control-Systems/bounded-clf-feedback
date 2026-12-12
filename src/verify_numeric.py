import numpy as np

from clf_family import Theta, feedback, logistic_profile, critical_slope, psi
from examples import Scalar, Circle, Pendulum, HPA, simulate

rng = np.random.default_rng(20261210)
ok = lambda msg: print("OK  " + msg)


def observed_rate(times, values, start, end):
    i, j = np.searchsorted(times, (start, end))
    return np.log(values[i] / values[j]) / (2.0 * (times[j] - times[i]))


N = 400_000
b = rng.normal(size=N) * 10.0 ** rng.uniform(-3, 1, N)
for one_sided in (False, True):
    rm = np.zeros(N) if one_sided else 10.0 ** rng.uniform(-1, 1, N)
    rp = 10.0 ** rng.uniform(-1, 1, N)
    r = np.where(b > 0, rm, rp)
    mu = np.abs(b) * r
    a = mu - 10.0 ** rng.uniform(-4, 1, N) * (1.0 + mu)
    for recentred in ((False,) if one_sided else (False, True)):
        u0 = rng.uniform(-0.999, 0.999, N) * np.where(rng.random(N) < 0.5, rm, rp) if recentred else 0.0
        if recentred:
            u0 = np.clip(u0, -0.999 * rm, 0.999 * rp)
        for m in (1.0, 2.0, 3.5):
            for k in (0.1, 1.0, 10.0):
                u = feedback(a, b, rm, rp, k=k, m=m, u0=u0)
                assert np.all(u >= -rm * (1 + 1e-12)) and np.all(u <= rp * (1 + 1e-12))
                assert np.all(a + b * u < 0.0)
ok("random data: u in U and a + b u < 0 for the basic and the recentred families")
hh = np.linspace(0.0, 0.95, 190001)
assert np.all(psi(hh)[1:] < 1.0 - hh[1:]) and np.all(np.diff(psi(hh)) < 0)
ok("psi is decreasing and psi(h) < 1 - h (sampled on (0, 0.95])")
tiny = 1e-18
assert np.isclose(Theta(tiny, 0.0, 1.0), 2.0 * tiny, rtol=1e-14, atol=0.0)
assert np.isclose(Theta(0.0, tiny, 1.0), tiny, rtol=1e-14, atol=0.0)
assert Theta(1.0, 0.0, 1.0) == 1.0
assert np.allclose(logistic_profile(np.array([-tiny, tiny]), 0.5, 1.0),
                   [-tiny, tiny], rtol=1e-14, atol=0.0)

xs = np.linspace(-2.0, 4.0, 6001)
for k in (0.5, 1.0, 4.0):
    assert np.allclose(Scalar.u(xs, k=k, m=2.0), Scalar.u_closed_form(xs, k=k, m=2.0), atol=1e-13)
e = 1e-6
jump = lambda m: (Scalar.u(np.array([e]), k=1.0, m=m)[0] - 0.0) / e
assert abs(jump(1.0) - 1.0) < 1e-5 and abs(jump(2.0)) < 1e-5
vals = [np.exp(-k) / 8 for k in (0.5, 1.0, 4.0)]
ok("scalar: closed form; u'(0+) = k for m = 1 and 0 for m = 2; "
   "Delta_k(1) = %.5f, %.5f, %.6f" % tuple(vals))
x = 1e-9
a_tiny, b_tiny = Scalar.ab(x)
for control in (Scalar.u, Scalar.u_closed_form):
    u_tiny = control(x, k=1.0, m=2.0)
    assert np.isclose(u_tiny, 3.0 * x**2, rtol=2e-14, atol=0.0)
    assert np.isclose(a_tiny + b_tiny * u_tiny, -2.0 * x**3, rtol=3e-14, atol=0.0)
ok("scalar at x=1e-9: u=3e-18 and a+b*u=-2e-27 to double precision")

ss = np.linspace(-0.9, 3.0, 2001)
pts = np.vstack([ss + Circle.r0, np.zeros_like(ss)])
assert np.allclose(Circle.u(pts), Circle.u_closed_form(ss), atol=1e-13)
radius = Circle.r0 + 1e-9
offset = radius - Circle.r0
assert np.isclose(Circle.u((radius, 0.0)), Circle.u_closed_form(offset),
                  rtol=1e-14, atol=0.0)
assert Circle.u_closed_form(offset) > 2.0 * offset**2
for x0 in ((0.2, 0.0), (2.5, 0.0), (0.0, -1.7)):
    ts, Y, U = simulate(Circle.rhs, Circle.u, x0, 60.0)
    s_t = np.hypot(Y[0], Y[1]) - Circle.r0
    assert np.all(np.diff(np.abs(s_t)) <= 1e-12)
    assert abs(s_t[-1]) < 0.2 * abs(s_t[0]) and U.min() >= 0.0 and U.max() < 1.0
ok("circle: closed form; |rho - r0| decreases monotonically; 0 <= u < 1")

Pn, c0, c1 = Pendulum, Pendulum.c_level, Pendulum.c_open
ks = critical_slope(Pn.P, Pn.A, Pn.g)
assert abs(ks - 1.25) < 1e-12
Msym = 0.5 * (Pn.P @ Pn.A + Pn.A.T @ Pn.P)
cvec = Pn.P @ Pn.g
assert np.linalg.eigvalsh(Msym - (ks + 1e-6) * np.outer(cvec, cvec)).max() < 0
assert np.linalg.eigvalsh(Msym - (ks - 1e-6) * np.outer(cvec, cvec)).max() > 0
n = 1601
g1 = np.linspace(-0.45, 0.45, n)
g2 = np.linspace(-0.9, 0.9, n)
Y1, Y2 = np.meshgrid(g1, g2)
a, b = Pn.ab([Y1, Y2])
Vv = Pn.V([Y1, Y2])
K = (Vv <= c0) & (Vv > 1e-12)
K1 = (Vv < c1) & (Vv > 1e-12)
rr = np.where(b > 0, Pn.r_minus, Pn.r_plus)
with np.errstate(divide="ignore", invalid="ignore"):
    ratio = np.where(np.abs(b) > 1e-12, np.maximum(a, 0) / np.abs(b), 0.0)
assert (a - np.abs(b) * rr)[K1].max() < 0
bound = 1.16 * np.sqrt(2 * c1) + (2 * c1) ** 1.5 / 6
assert ratio[K1].max() < bound < 0.5
ok("pendulum: kappa_* = 1.25; sampled sup a_+/|b| on {V<%.3f} = %.4f (on K: %.4f) "
   "< analytic bound %.5f < 1/2" % (c1, ratio[K1].max(), ratio[K].max(), bound))
u0g = Pn.u0([Y1, Y2])
res = a + b * u0g
ug = Pn.u([Y1, Y2])
ubase = Pn.u([Y1, Y2], recentred=False)
assert (a + b * ug)[K].max() < 0 and (a + b * ubase)[K].max() < 0
assert ug[K].min() > -Pn.r_minus and ug[K].max() < Pn.r_plus
frac = (res[K] > 0).mean()
ok("pendulum (kappa = 2): nominal feedback alone gives a + b u0 > 0 on %.2f%% of K "
   "(max %.4f); recentred law: max(a + b u) on K = %.2e" % (100 * frac, res[K].max(), (a + b * ug)[K].max()))
assert 0.005 < frac < 0.03
def L_base(d):
    return -2.0 * max(Pn.Q(d), 0.0) / (d[0] + d[1])
for d in ((1.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, -3.0), (-2.0, 1.0)):
    d = np.array(d)
    t = 1e-6
    q_base = float(Pn.u(t * d, recentred=False)) / t
    q_rec = float(Pn.u(t * d)) / t
    assert abs(q_base - L_base(d)) < 2e-4 * (1 + abs(L_base(d)))
    assert abs(q_rec - (-2.0) * (d[0] + d[1])) < 2e-4 * (1 + abs(d).sum())
ok("pendulum: u(td)/t -> L(d) (basic family) and -> -2(d1+d2) (recentred family)")
for d in ((1.0, 0.0), (0.0, 1.0), (1.0, 1.0)):
    d = np.array(d)
    ell = d[0] + d[1]
    Lk = -1.0 * ell - 2.0 * max(Pn.Q(d) - 1.0 * ell ** 2, 0.0) / ell
    assert abs(float(Pn.u(1e-6 * d, kappa=1.0)) / 1e-6 - Lk) < 5e-4
ok("pendulum: for kappa = 1 < kappa_* the directional derivative is "
   "-kappa*ell - 2 (Q - kappa ell^2)_+/ell")
def num_grad(ufun, y, hstep=1e-7):
    return np.array([(float(ufun(y + hstep * e)) - float(ufun(y - hstep * e))) / (2 * hstep)
                     for e in np.eye(len(y))])
angles = np.linspace(0.0, 2 * np.pi, 73)[:-1] + 0.01
G_rec = np.array([num_grad(lambda y: Pn.u(y), 1e-3 * np.array([np.cos(t), np.sin(t)])) for t in angles])
G_bas = np.array([num_grad(lambda y: Pn.u(y, recentred=False), 1e-3 * np.array([np.cos(t), np.sin(t)]))
                  for t in angles])
assert np.abs(G_rec - np.array([-2.0, -2.0])).max() < 2e-2
assert np.ptp(G_bas[:, 0]) > 1.0
ok("pendulum: grad u -> (-2,-2) at the origin for the recentred law (max deviation %.1e at |y| = 1e-3); "
   "for the basic law the gradient varies with the direction (range %.2f)"
   % (np.abs(G_rec - np.array([-2.0, -2.0])).max(), np.ptp(G_bas[:, 0])))
Acl = Pn.A - Pn.kappa * np.outer(Pn.g, cvec)
assert np.allclose(np.linalg.eigvals(Acl), [-1.0, -1.0], atol=1e-6)
pendulum_laws = (("basic", lambda y: Pn.u(y, recentred=False)),
                 ("recentred", Pn.u), ("nominal", Pn.u0))
for y0 in Pn.initial_states:
    assert Pn.V(np.array(y0)) <= c0
    for name, control in pendulum_laws:
        ts, Y, U = simulate(Pn.rhs, control, y0, 20.0)
        Vs = Pn.V(Y)
        av, bv = Pn.ab(Y)
        residual = av + bv * Pn.u0(Y)
        rate = observed_rate(ts, Vs, 6.0, 10.0)
        assert U.min() >= -Pn.r_minus and U.max() <= Pn.r_plus
        if name != "nominal" or y0 != Pn.comparison_state:
            assert np.all(np.diff(Vs)[Vs[:-1] > 1e-20] < 0)
        if name == "basic":
            assert 0.22 < rate < 0.24
        else:
            assert 0.82 < rate < 0.91
        if name == "recentred" and y0 != Pn.comparison_state:
            assert residual.max() <= 0.0
        if y0 == Pn.comparison_state:
            assert np.isclose(Vs[0], 0.0772)
            assert np.isclose(residual[0], 0.01006939, atol=1e-8)
            if name == "recentred":
                assert np.isclose(av[0] + bv[0] * U[0], -0.00905562, atol=1e-8)
            if name == "nominal":
                assert 0.0839 < Vs.max() < 0.0840 and Vs[-1] < Vs[0]
        print(f"      y0={y0} {name:9} |y(20)|={np.linalg.norm(Y[:, -1]):.8g} "
              f"rate[6,10]={rate:.6f} Vmax={Vs.max():.8f} at t={ts[Vs.argmax()]:.3f} "
              f"dV(0)={av[0]+bv[0]*U[0]:+.8f} u in [{U.min():.6f}, {U.max():.6f}]")
ok("pendulum: basic and recentred controls decrease V; the nominal trajectory "
   "from (0.10, 0.28) crosses V=0.08")

Hp = HPA
E1, E2, E3 = Hp.equilibria()
for E in (E1, E2, E3):
    assert np.abs(Hp.field(E)).max() < 1e-14
print("      E1 =", np.array2string(E1, precision=12))
print("      E2 =", np.array2string(E2, precision=12))
print("      E3 =", np.array2string(E3, precision=12))
J = Hp.jacobian(E2)
Jfd = np.column_stack([(Hp.f(1e-6 * e, E2) - Hp.f(-1e-6 * e, E2)) / 2e-6 for e in np.eye(3)])
assert np.allclose(J, Jfd, atol=1e-8)
w, vec = np.linalg.eig(J)
order = np.argsort(-w.real)
w, vec = w.real[order], vec.real[:, order]
vu = vec[:, 0] / np.linalg.norm(vec[:, 0])
vu *= np.sign(vu[0])
print("      J =\n", np.array2string(J, precision=8))
print("      spec(J) =", np.array2string(w, precision=8), " v_u =", np.array2string(vu, precision=5))
Ms = 0.5 * (Hp.P @ J + J.T @ Hp.P)
print("      eig sym(PJ) =", np.array2string(np.linalg.eigvalsh(Ms), precision=4))
kh = critical_slope(Hp.P, J, Hp.g)
ch = Hp.P @ Hp.g
assert np.linalg.eigvalsh(Ms - (kh + 1e-6) * np.outer(ch, ch)).max() < 0
assert np.linalg.eigvalsh(Ms - (kh - 1e-6) * np.outer(ch, ch)).max() > 0
Jcl = J - Hp.kappa * np.outer(Hp.g, ch)
wcl = np.linalg.eigvals(Jcl)
assert wcl.real.max() < 0
gam = Hp.G(E2[2])
Qker = np.array([[-4.79, gam / 2], [gam / 2, -0.964]])
print("      gamma = G(xi3) = %.12f; eig of Q on ker ell: %s" % (gam, np.linalg.eigvalsh(Qker)))
Qh = lambda d: d @ Hp.P @ J @ d
print("      Q(1,0,1)=%.4f Q(0,1,1)=%.4f Q(1,1,2)=%.4f L(1,1,2)=%.3f" % (
    Qh(np.array([1., 0, 1])), Qh(np.array([0., 1, 1])), Qh(np.array([1., 1, 2])),
    -8 * Qh(np.array([1., 1, 2])) / 2))
ok("HPA: kappa_* = %.4f; closed-loop spectrum for kappa = 20: %s" % (kh, np.array2string(np.sort_complex(wcl), precision=4)))
n = 141
g12 = np.linspace(-0.18, 0.18, n)
g3 = np.linspace(-0.36, 0.36, 2 * n - 1)
Y1, Y2, Y3 = np.meshgrid(g12, g12, g3, indexing="ij")
a, b = Hp.ab([Y1, Y2, Y3], E2)
Vv = Hp.V([Y1, Y2, Y3])
K = (Vv <= Hp.c_level) & (Vv > 1e-12)
with np.errstate(divide="ignore", invalid="ignore"):
    ratio = np.where(np.abs(b) > 1e-12, np.maximum(a, 0) / np.abs(b), 0.0)
assert ratio[K].max() < 1.99344
u0g = Hp.u0([Y1, Y2, Y3])
ug = Hp.u([Y1, Y2, Y3], E2=E2)
res = a + b * u0g
assert (a + b * ug)[K].max() < 0 and np.abs(ug[K]).max() < Hp.r_plus
ok("HPA: sampled sup a_+/|b| on K = %.4f < 1.99344; nominal feedback alone fails on %.2f%% of K "
   "(max %.4f)" % (ratio[K].max(), 100 * (res[K] > 0).mean(), res[K].max()))
lo = E2 - np.sqrt(2 * Hp.c_level / np.diag(Hp.P))
print("      K is contained in x_i >= %s" % np.array2string(lo, precision=4))
assert lo.min() > 0 and lo[2] > 0.45
t = 1e-6
for d in (np.array([1., 0, 1]), np.array([0., 1, 1]), np.array([1., 1, 2])):
    Lb = -8.0 * max(Qh(d), 0.0) / d[2]
    assert abs(float(Hp.u(t * d, recentred=False, E2=E2)) / t - Lb) < 1e-3 * (1 + abs(Lb))
    assert abs(float(Hp.u(t * d, E2=E2)) / t + Hp.kappa * 0.25 * d[2]) < 1e-3 * (1 + abs(d[2]) * 5)
ok("HPA: directional derivatives at the origin (basic: L(d); recentred: -5 d3)")
hpa_ic = [0.15 * vu, -0.15 * vu, np.array([0.09, -0.09, 0.18])]
rhs_h = lambda y, u: Hp.f(y, E2) + Hp.g * u
for y0 in hpa_ic:
    assert Hp.V(y0) <= Hp.c_level
    for name, control in (("basic", lambda y: Hp.u(y, recentred=False, E2=E2)),
                          ("recentred", lambda y: Hp.u(y, E2=E2)), ("nominal", Hp.u0)):
        ts, Y, U = simulate(rhs_h, control, y0, 30.0, n=3001)
        Vs = Hp.V(Y)
        assert np.all(np.diff(Vs)[Vs[:-1] > 1e-22] < 0) and np.abs(U).max() < 1.0
        rate = observed_rate(ts, Vs, 10.0, 15.0)
        print(f"      y0={np.array2string(y0, precision=4)} {name:9} "
              f"|y(15)|={np.linalg.norm(Y[:, 1500]):.8g} |y(30)|={np.linalg.norm(Y[:, -1]):.8g} "
              f"max|u|={np.abs(U).max():.3f} rate[10,15]={rate:.6f}")
        if name == "basic":
            assert 0.038 < rate < 0.045
        else:
            assert abs(rate + wcl.real.max()) < 0.001
        if name == "recentred":
            av, bv = Hp.ab(Y, E2)
            assert np.all(av + bv * Hp.u0(Y) <= 0.0)
ok("HPA: V decreases along the three simulated closed loops; the nominal and "
   "recentred controls have the same observed rate to three decimal places")
for y0 in hpa_ic:
    ts, Y, U = simulate(rhs_h, lambda y: 0.0, y0, 30.0, n=3001)
    x_end = Y[:, -1] + E2
    dist = [np.linalg.norm(x_end - E) for E in (E1, E2, E3)]
    assert Hp.V(Y[:, -1]) > Hp.c_level and min(dist[0], dist[2]) < 1e-2
ok("HPA: the open-loop solutions from the same initial states leave K (towards E1 or E3)")

print("\nAll numerical checks passed.")
