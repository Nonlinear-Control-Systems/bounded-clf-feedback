# Differentiable bounded feedback from control Lyapunov functions

**Horacio Leyva and Jesús F. Espinoza** · Universidad de Sonora

[Interactive examples](https://nonlinear-control-systems.github.io/bounded-clf-feedback/) · [Mathematical results](https://nonlinear-control-systems.github.io/bounded-clf-feedback/results.html) · [Videos](https://nonlinear-control-systems.github.io/bounded-clf-feedback/#videos) · [Numerical data](docs/data/table1.csv) · [Reproduction guide](REPRODUCING.md)

A bounded feedback law can stabilize an equilibrium and still fail to be differentiable there. The examples below show how the choice of a nominal feedback affects differentiability, the decrease of a control Lyapunov function and the rate at which trajectories approach the equilibrium.

[![Inverted pendulum with the recentred input, Lyapunov function and control signals for three laws](docs/media/pendulum.png)](https://nonlinear-control-systems.github.io/bounded-clf-feedback/pendulum.html)

## Main results

Consider $\dot x=f(x)+g(x)u$ on an open neighbourhood $\Omega$ of the origin, with $f(0)=0$ and a scalar input in $[-r^-(x),r^+(x)]$. The vector fields and the two bound magnitudes are of class $C^1$. Each magnitude is everywhere positive or identically zero, and at least one is positive.

Let $V$ be a control Lyapunov function for these bounds. Write $a=L_fV$ and $b=L_gV$, so that $\dot V=a+bu$. The [basic feedback](src/clf_family.py) depends on a gain $k\gt 0$ and a damping exponent $m\geq 1$. It satisfies the input constraints and makes $\dot V$ strictly negative at every nonzero state.

**Continuous differentiability.** Suppose $a,b\in C^1(\Omega)$ and $m\gt 1$. The basic feedback belongs to $C^1(\Omega)$ if and only if the same holds for the function

$$
w(x)=
\begin{cases}
\max\lbrace a(x),0\rbrace/b(x), & b(x)\ne 0,\\
0, & b(x)=0.
\end{cases}
$$

**Differentiability at a point.** The feedback may have zero derivative at the origin and fail to be differentiable at points arbitrarily close to it. [The example in Remark 5.7(iv)](https://nonlinear-control-systems.github.io/bounded-clf-feedback/corners.html) exhibits this behaviour on the parabola $y=x^2$.

**Recentring.** For two-sided bounds, write $u=u_0+v$, where $u_0$ is a continuously differentiable nominal feedback that lies strictly inside the input interval and vanishes at the origin. Applying the construction to the residual input $v$ preserves the bounds and strict decrease. Under the [equilibrium hypotheses and strict Lyapunov inequality](https://nonlinear-control-systems.github.io/bounded-clf-feedback/results.html#equilibrium), the recentred law preserves the nominal gain and the equilibrium is locally exponentially stable.

## Examples

| System | Interactive view | Video | Figure |
|---|---|---|---|
| Inverted pendulum | [Compare three laws from five initial states](https://nonlinear-control-systems.github.io/bounded-clf-feedback/pendulum.html) | [31 s](docs/media/pendulum.mp4) | [Fig. 2](docs/figures/fig_pendulum.pdf) |
| Hypothalamic–pituitary–adrenal axis | [Compare closed-loop and unforced trajectories](https://nonlinear-control-systems.github.io/bounded-clf-feedback/hpa.html) | [30 s](docs/media/hpa.mp4) | [Fig. 3](docs/figures/fig_hpa.pdf) |
| Unit circle | [Follow the radial error](https://nonlinear-control-systems.github.io/bounded-clf-feedback/circle.html) | [27 s](docs/media/circle.mp4) | |
| Scalar system | [Vary the gain and exponent](https://nonlinear-control-systems.github.io/bounded-clf-feedback/scalar.html) | [23 s](docs/media/scalar.mp4) | [Fig. 1](docs/figures/fig_scalar.pdf) |
| Loss of differentiability | [Compare the one-sided derivatives](https://nonlinear-control-systems.github.io/bounded-clf-feedback/corners.html) | [18 s](docs/media/corners.mp4) | |

For the **pendulum** starting at $(0.10,0.28)$, the nominal trajectory leaves the sublevel set $V\leq 0.08$ and returns. The largest sampled value is $0.08395$ at $t=0.725$. The recentred trajectory remains in the set. Select **Show peak** and switch laws to compare them at that instant.

For the **HPA model**, the nominal and recentred decay rates over $[10,15]$ both round to $0.782$ for each of three initial states. The basic law gives rates from $0.039$ to $0.044$. These are finite-time estimates. The [comparison table](https://nonlinear-control-systems.github.io/bounded-clf-feedback/results.html#comparisons) specifies the observation times and the rate formula.

## Run locally

Open [`docs/index.html`](docs/index.html) in a browser after cloning or downloading this repository. The examples and videos run offline. Python is only needed to repeat the computations or rebuild the assets.

```bash
git clone https://github.com/Nonlinear-Control-Systems/bounded-clf-feedback.git
cd bounded-clf-feedback
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python src/verify_symbolic.py
python src/verify_numeric.py
```

The [reproduction guide](REPRODUCING.md) describes the solver, initial conditions, data columns, rendering commands and browser checks. The [Python sources](src/) implement the feedback laws, models and numerical experiments. The [site directory](docs/) contains the interactive pages and their assets.

## Related work

The scalar construction for $m=1$ corresponds to the formula of [Leyva, Suárez and Solís-Daun (2003), Eqs. (7)–(9)](https://amca.mx/memorias/amca2003/Articulos/M49Leyva27.pdf). For a separate example with control values in a triangle, see [Stabilization of affine systems with polytopic control value sets](https://github.com/Nonlinear-Control-Systems/Stabilization-of-affine-systems-with-polytopic-control-value-sets).

The full title of this work is *Differentiable bounded feedback from control Lyapunov functions under asymmetric and one-sided input constraints*. The [citation metadata](CITATION.cff) identify the authors and software.

## License

This project is distributed under the [MIT License](LICENSE).
