import sympy as sp

R = sp.Rational
ok = lambda msg: print("OK  " + msg)

eta, zeta, k = sp.symbols("eta zeta k", real=True)
psi = (1 - eta) ** (1 + 1 / (1 - eta))
ser_log = sp.series(sp.log(psi), eta, 0, 4).removeO()
assert sp.expand(ser_log - (-2 * eta - 2 * eta**2 - R(13, 6) * eta**3)) == 0
ser = sp.series(psi, eta, 0, 4).removeO()
assert sp.expand(ser - (1 - 2 * eta + R(1, 2) * eta**3)) == 0
Theta = 1 - psi * sp.exp(-k * zeta)
assert sp.simplify(sp.diff(Theta, eta).subs({eta: 0, zeta: 0})) == 2
assert sp.simplify(sp.diff(Theta, zeta).subs({eta: 0, zeta: 0}) - k) == 0
lam = sp.symbols("lambda", positive=True)
logpsi_l = (1 + 1 / lam) * sp.log(lam)
assert sp.simplify(sp.diff(logpsi_l, lam) - (1 + lam - sp.log(lam)) / lam**2) == 0
ok("psi = 1 - 2 eta + eta^3/2 + O(eta^4); Theta_eta(0,0) = 2; Theta_zeta(0,0) = k")

a, mu, tau, u0, rm, rp, bb = sp.symbols("a mu tau u_0 r_m r_p b", real=True)
aplus = sp.symbols("a_plus", nonnegative=True)
lam_ = 1 - aplus / mu
decrease = a - mu * (1 - lam_ * sp.exp(tau))
assert sp.simplify(decrease - (a - mu + (mu - aplus) * sp.exp(tau))) == 0
assert sp.expand((a + bb * u0) - bb * (rm + u0) - (a - bb * rm)) == 0
assert sp.expand((a + bb * u0) - (-bb) * (rp - u0) - (a - (-bb) * rp)) == 0
ok("a + b u = a - mu + (mu - a_+) e^tau;  residual identity a~ - mu~ = a - mu")

x, kk, m = sp.symbols("x k m", positive=True)
phi = sp.symbols("phi", positive=True)
lam_s = sp.cancel(1 - phi / (1 + phi))
assert lam_s == 1 / (1 + phi)
log_def = sp.log(lam_s) + sp.log(lam_s) / lam_s - kk * x**m
log_closed = -kk * x**m - (2 + phi) * sp.log(1 + phi)
assert sp.simplify(sp.expand_log(log_def - log_closed, force=True)) == 0
u_closed = 1 - sp.exp(-kk * x**m) / (1 + phi) ** (2 + phi)
u2 = u_closed.subs({phi: x**2, kk: 1, m: 2})
assert sp.expand(sp.series(u2, x, 0, 6).removeO() - (3 * x**2 - R(9, 2) * x**4)) == 0
Delta = (x - x**3 / (1 + x**2)) * sp.exp(-(1 + x**2) * sp.log(1 + x**2) - kk * x**2)
assert sp.simplify(Delta.subs(x, 1) - sp.exp(-kk) / 8) == 0
ok("scalar example: closed form, expansion 3x^2 - 9x^4/2, Delta_k(1) = e^{-k}/8")

x1, x2, r0 = sp.symbols("x1 x2 r0", real=True)
rho = sp.sqrt(x1**2 + x2**2)
s_ = rho - r0
gam = s_**2 / (1 + s_**2)
F = sp.Matrix([gam * x1 - x2, x1 + gam * x2])
gvec = sp.Matrix([-x1, -x2])
V = s_**2 / 2
gradV = sp.Matrix([sp.diff(V, x1), sp.diff(V, x2)])
assert sp.simplify((gradV.T * F)[0] - rho * s_**3 / (1 + s_**2)) == 0
assert sp.simplify((gradV.T * gvec)[0] + rho * s_) == 0
ok("circle example: a = rho s^3/(1+s^2), b = -rho s")

y1, y2, kap = sp.symbols("y1 y2 kappa", real=True)
P = sp.Matrix([[2, 1], [1, 1]])
A = sp.Matrix([[0, 1], [1, 0]])
g = sp.Matrix([0, 1])
y = sp.Matrix([y1, y2])
Vp = (y.T * P * y)[0] / 2
assert sp.expand(Vp - (y1**2 + (y1 + y2) ** 2) / 2) == 0
f = sp.Matrix([y2, sp.sin(y1)])
a_p = sp.expand((y.T * P * f)[0])
b_p = sp.expand((y.T * P * g)[0])
Q = sp.expand((y.T * P * A * y)[0])
assert b_p == y1 + y2
assert Q == y1**2 + 3 * y1 * y2 + y2**2
assert sp.expand(a_p - (Q + (sp.sin(y1) - y1) * b_p)) == 0
assert sp.expand(Q.subs(y2, -y1) + y1**2) == 0
Msym = (P * A + A.T * P) / 2
c = P * g
kstar = 1 / (c.T * Msym.inv() * c)[0]
assert kstar == R(5, 4)
eigs = sp.Matrix(Msym - kap * c * c.T).eigenvals()
assert set(eigs.keys()) == {R(-1, 2), R(5, 2) - 2 * kap}
p1, p2, p3 = sp.symbols("p1 p2 p3", positive=True)
Pg = sp.Matrix([[p1, p2], [p2, p3]])
Mg = (Pg * A + A.T * Pg) / 2
cg = Pg * g
kstar_g = sp.simplify(1 / (cg.T * Mg.inv() * cg)[0])
assert sp.simplify(kstar_g - ((p1 + p3) ** 2 - 4 * p2**2) / (4 * p2 * (p1 * p3 - p2**2))) == 0
Acl = A - 2 * g * c.T
assert Acl == sp.Matrix([[0, 1], [-1, -2]]) and Acl.eigenvals() == {-1: 2}
Qt = sp.expand(Q - 2 * b_p**2)
assert Qt == -y1**2 - y1 * y2 - y2**2
t_, s_l = sp.symbols("t s", real=True)
assert sp.expand(Q.subs({y1: t_, y2: s_l - t_}) - (s_l**2 + t_ * s_l - t_**2)) == 0
assert sp.expand((2 * Vp).subs({y1: t_, y2: s_l - t_}) - (t_**2 + s_l**2)) == 0
tau_ = sp.symbols("tau", real=True)
Gfun = (1 + tau_ - tau_**2) / sp.sqrt(1 + tau_**2)
crit = sp.together(sp.diff(Gfun, tau_))
numer = sp.expand(sp.numer(crit))
assert sp.expand(numer + (tau_**3 + 3 * tau_ - 1)) == 0
cubic = sp.Poly(tau_**3 + 3 * tau_ - 1, tau_)
assert cubic.count_roots() == 1
lo, hi = R(322, 1000), R(323, 1000)
assert cubic.eval(lo) < 0 < cubic.eval(hi)
quart = sp.Poly(R(29, 25) ** 2 * (1 + tau_**2) - (1 + tau_ - tau_**2) ** 2, tau_)
r_lo, r_hi = (1 - sp.sqrt(5)) / 2, (1 + sp.sqrt(5)) / 2
assert quart.count_roots(R(-62, 100), R(162, 100)) == 0 and quart.eval(0) > 0
assert R(-62, 100) < r_lo and r_hi < R(162, 100)
Gam = sp.N(Gfun.subs(tau_, sp.nsolve(tau_**3 + 3 * tau_ - 1, 0.3)), 12)
bound = R(29, 25) * sp.sqrt(R(17, 100)) + R(17, 100) ** R(3, 2) / 6
assert bound < R(1, 2)
ok(f"pendulum: kappa_* = 5/4, Gamma = {Gam} < 29/25, sup a_+/|b| on {{V<0.085}} < {sp.N(bound, 6)} < 1/2")
L = lambda d1, d2: -2 * max(Q.subs({y1: d1, y2: d2}), 0) / b_p.subs({y1: d1, y2: d2})
assert (L(1, 0), L(0, 1), L(1, 1)) == (-2, -2, -5)
ok("pendulum: L(1,0) = L(0,1) = -2, L(1,1) = -5 (not additive)")

t = sp.symbols("t", real=True)
c464 = R(58, 125)
H = 1 + 4 * t**5 / (1 + t**5) - t**5 / (t**5 + c464**5)
G = 1 - R(1, 2) * t**5 / (1 + t**5)
eq = G * H / R(479, 100) - R(241, 250) * R(251, 1000) * t
eq_num = sp.Poly(sp.cancel(eq).as_numer_denom()[0], t)
assert eq_num.degree() == 16 and eq_num.count_roots(0, sp.oo) == 3
mid_lo, mid_hi = R(8039, 10000), R(8040, 10000)
assert eq_num.count_roots(mid_lo, mid_hi) == 1
dH = sp.diff(H, t)
dH_num = sp.Poly(sp.cancel(dH).as_numer_denom()[0], t)
assert dH_num.count_roots(mid_lo, mid_hi) == 0 and dH_num.eval(mid_lo) > 0
assert H.subs(t, mid_hi) / R(479, 100) < R(223, 1000)
ok("HPA: exactly three positive equilibria; 0.8039 < xi_3 < 0.8040; xi_1 < 0.223")

lo_, hi_ = R(9, 20), R(29, 25)
for signed in (R(101, 20) - dH, R(101, 20) + dH):
    n_, d_ = sp.cancel(signed).as_numer_denom()
    assert sp.Poly(n_, t).count_roots(lo_, hi_) == 0
    assert n_.subs(t, lo_) > 0 and d_.subs(t, lo_) > 0
ok("HPA: |H'(t)| < 5.05 on [9/20, 29/25]")
assert R(8039, 10000) - sp.sqrt(R(151, 1250)) > lo_ and R(8040, 10000) + sp.sqrt(R(151, 1250)) < hi_
dG = sp.diff(G, t)
assert sp.simplify(dG + R(5, 2) * t**4 / (1 + t**5) ** 2) == 0
assert sp.factor(sp.diff(-dG, t) - 5 * t**3 * (2 - 3 * t**5) / (1 + t**5) ** 3) == 0
gmax = R(5, 2) * R(2, 3) ** R(4, 5) / (1 + R(2, 3)) ** 2
assert sp.simplify(gmax**5 < R(162671, 250000) ** 5) == sp.true
assert R(1, 4) - R(223, 1000) * R(162671, 250000) > 0
ok(f"HPA: max |G'| = {sp.N(gmax, 10)} < 0.650684 (attained at t^5 = 2/3)")

q1, q2, s3, xi1, xi2, xi3 = sp.symbols("y1 y2 s xi1 xi2 xi3", real=True)
Hf, Gf = sp.Function("H"), sp.Function("G")
f1 = Hf(xi3 + s3) - R(479, 100) * (xi1 + q1)
f2 = Gf(xi3 + s3) * (xi1 + q1) - R(241, 250) * (xi2 + q2)
f3 = (xi2 + q2) - R(251, 1000) * (xi3 + s3)
a_h = q1 * f1 + q2 * f2 + R(1, 4) * s3 * f3
rel = {Hf(xi3): R(479, 100) * xi1, xi2: R(251, 1000) * xi3}
Rm = sp.Matrix([[R(479, 100), -Gf(xi3 + s3) / 2], [-Gf(xi3 + s3) / 2, R(241, 250)]])
cvec = sp.Matrix([Hf(xi3 + s3) - Hf(xi3),
                  xi1 * (Gf(xi3 + s3) - Gf(xi3)) + s3 / 4])
pv = sp.Matrix([q1, q2])
target = -(pv.T * Rm * pv)[0] + (cvec.T * pv)[0] - R(251, 4000) * s3**2
diff_ = sp.expand(a_h - target)
diff_ = sp.expand(diff_.subs(Hf(xi3), R(479, 100) * xi1))
diff_ = sp.expand(diff_.subs(xi2, Gf(xi3) * xi1 / R(241, 250)))
assert sp.simplify(diff_.subs(Gf(xi3) * xi1, R(241, 250) * R(251, 1000) * xi3)) == 0 or \
    sp.simplify(diff_.subs(xi1, R(241, 250) * R(251, 1000) * xi3 / Gf(xi3))) == 0
R1 = sp.Matrix([[R(479, 100), -R(1, 2)], [-R(1, 2), R(241, 250)]])
ell_b = sp.Matrix([R(101, 20), R(1, 4)])
C_hpa = (ell_b.T * R1.inv() * ell_b)[0] / 4 - R(251, 4000)
assert C_hpa == R(313125343, 218378000) and C_hpa < R(1433869, 1000000)
assert 16 * C_hpa**2 * R(151, 1250) < R(199344, 100000) ** 2 < 4
ok(f"HPA: a <= C s^2 with C = {sp.N(C_hpa, 9)}; 4 C sqrt(0.1208) = "
   f"{sp.N(4 * C_hpa * sp.sqrt(R(151, 1250)), 8)} < 2")

ks = lambda d1, d2: -(Q + sp.sqrt(Q**2 + b_p**4)).subs({y1: d1, y2: d2}) / b_p.subs({y1: d1, y2: d2})
assert sp.simplify(ks(1, 0) + ks(0, 1) - ks(1, 1)) != 0
ok("Sontag's formula with quadratic data: k(1,0) + k(0,1) != k(1,1)")

print("\nAll symbolic checks passed.")
