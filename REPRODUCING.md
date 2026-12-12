# Reproducing the calculations and visualizations

The [gallery](https://nonlinear-control-systems.github.io/bounded-clf-feedback/) and the [results](https://nonlinear-control-systems.github.io/bounded-clf-feedback/results.html) run in a browser. For offline use, keep the contents of `docs/` together and open `docs/index.html`. Each interactive page embeds its numerical arrays and plotting code. Video playback uses the MP4 files in `docs/media/`.

## Environment

Run the commands from the root of the repository. The reference environment uses Python 3.13.5 on Linux. The dependencies are pinned in [requirements.txt](requirements.txt). The browser checks use [requirements-browser.txt](requirements-browser.txt), which includes the base requirements.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

Use a fresh environment to repeat the calculations. The optional `--cache .cache` argument retains the numerical arrays for subsequent commands. Omit it to integrate again. Run Python with assertions enabled.

## Verify the mathematics and numerical examples

```bash
python src/verify_symbolic.py
python src/verify_numeric.py
python src/render.py check --cache .cache
```

- [Symbolic checks](src/verify_symbolic.py) cover the decrease identity, the change of input, the scalar and radial formulas, and algebraic bounds for the pendulum and the HPA model.
- [Numerical checks](src/verify_numeric.py) test the feedback on sampled data, compute directional difference quotients and integrate the examples. A percentage of grid points is a sample proportion. It gives no exact volume for a sublevel set.
- [Trajectory checks](src/dynamics.py) reproduce the rounded ranges in [Table 1](docs/data/table1.csv), the nominal pendulum peak and the signs of the two initial Lyapunov derivatives. They also check the scalar formula, angular motion and one-sided derivatives in the example of a corner. The `check` command rewrites the CSV.

[clf_family.py](src/clf_family.py) evaluates the bounded feedback with `log1p` and `expm1`. [examples.py](src/examples.py) defines the four systems and integrates them with the DOP853 method in SciPy. The relative tolerance is `1e-11`, the absolute tolerance is `1e-13` and the maximum internal step is 0.02. Output times are uniformly spaced. The one-sided examples both use the interval $[0,1]$.

| Example | Initial data in display order | Interval | Samples |
|---|---|---|---:|
| Inverted pendulum | $(0.25,0.05)$, $(-0.20,0.54)$, $(0.30,-0.55)$, $(-0.22,-0.10)$, $(0.10,0.28)$ | $[0,20]$ | 4,001 |
| HPA axis | $0.15v_u$, $-0.15v_u$, $(0.09,-0.09,0.18)$ | $[0,30]$ | 3,001 |
| Unit circle | $(0.2,0)$, $(2.5,0)$, $(0,-1.7)$ | $[0,60]$ | 4,001 |
| Scalar system | $1.8$ and $-0.5$, chosen for illustration | $[0,15]$ | 3,001 |

For the pendulum, the first coordinate is the angular displacement from the upright position. The admissible interval is $[-0.5,1]$. For the HPA model, the initial data are displacements from the middle equilibrium $E_2$. The vector $v_u$ is a unit eigenvector of the unstable linear mode at $E_2$, oriented so that its first component is positive. The admissible interval is $[-2,2]$. Both models use $k=1$ and $m=2$. The nominal slopes are specified by $\kappa=2$ and $\kappa=20$, respectively.

For the unit circle, the target radius is one and $(k,m)=(1,2)$. The scalar example uses $(k,m)=(0.5,2),(1,2),(4,2),(1,1)$. On the negative half-line the four inputs vanish, so all four trajectories coincide.

In [Remark 5.7(iv)](https://nonlinear-control-systems.github.io/bounded-clf-feedback/corners.html), $t$ parametrizes a parabola. The view samples 1,001 logarithmically spaced magnitudes from 0.46 to 0.02 and allows either sign. Set $x=t$ and $y=t^2(1+z)$. To keep the corner visible, the upper plot shows

$$
\frac{u(t,t^2(1+z))-u(t,t^2)}{t^3}.
$$

For $k=1$ and $m=2$, the one-sided derivatives in the original variable $y$ are $4t\exp(-t^2)$ from below and zero from above. The lower plot shows these derivatives. The video uses positive $t$.

## Reading the data

Each row of [table1.csv](docs/data/table1.csv) records one controlled run. The 15 pendulum runs and nine HPA runs compare the basic, recentred and nominal laws. The additional three unforced HPA trajectories appear in the interactive view and video.

| Columns | Meaning |
|---|---|
| `model`, `start`, `feedback` | System, one-based index in the list above, and feedback law |
| `T`, `norm_at_T` | Observation time and Euclidean norm of the displacement from the target at that time |
| `t1`, `t2`, `rate` | Interval and empirical rate $\log(V(y(t_1))/V(y(t_2)))/(2(t_2-t_1))$ |
| `max_V`, `t_at_max_V` | Largest sampled Lyapunov value over the full run and the first sample time at which it occurs |
| `min_u`, `max_u` | Extreme sampled input values over the full run |

For the pendulum $T=20$ and the rate interval is $[6,10]$. For the HPA model $T=15$ and the rate interval is $[10,15]$, although the integration continues to 30. Small differences in floating-point arithmetic can affect the final digits.

## Rebuild the figures, videos and pages

```bash
python src/make_figures.py
python src/render.py all --cache .cache
python src/build_demo.py --cache .cache
python src/check_videos.py
```

The figure script writes the three PDFs in `docs/figures/`. The renderer regenerates the CSV, five videos and PNG covers. The HTML generator writes the gallery and five interactive pages from [panel.html.in](src/panel.html.in) and [the interactive sources](src/interactive/). [results.html](docs/results.html) contains the mathematical statements and the comparison table.

To render a single frame at six seconds of playback or rebuild just the HPA view, run

```bash
python src/render.py pendulum --cache .cache --still 6 --width 1280 --out preview
python src/build_demo.py hpa --cache .cache
```

The films slow down near short transients. The moving label gives model time or the curve parameter. The renderer interpolates the samples for display. The video check decodes all 3,870 frames and verifies H.264 encoding, 1920 × 1080 resolution, timestamps and playback at 30 frames per second. Rasterization and compression may vary by platform.

## Browser checks and GitHub Pages

```bash
python -m pip install -r requirements-browser.txt
python -m playwright install chromium --only-shell
python src/check_interactive.py --cache .cache
```

The offline browser test compares the embedded arrays with the Python data and checks navigation, controls, marked events and layouts at six viewport widths. The static site is served from `/docs` on the `main` branch. The file `docs/.nojekyll` allows the HTML, figures and media to be served directly.
