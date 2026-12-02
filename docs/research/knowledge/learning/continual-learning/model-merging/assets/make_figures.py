"""Draw the figures of the model-merging docs, in the folder above, into this one.

usage (from the repository root; matplotlib is in the project's dev dependencies):
    uv run python \
        docs/research/knowledge/learning/continual-learning/model-merging/assets/make_figures.py

The synthetic figures are illustrative: made from simple formulas or tiny computations,
each with its own fixed random seed, so the same command always draws the same picture.
The figures with published numbers copy them from the verified literature notes or from
the paper named next to each. The PNGs are committed next to this file; rerun it after
changing a figure, and commit both.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent
BLUE, ORANGE, GREEN, GRAY = "#1f77b4", "#ff7f0e", "#2ca02c", "#7f7f7f"
RED, PURPLE, BROWN = "#d62728", "#9467bd", "#8c564b"
LIGHT = "#d9d9d9"
BOX = {"fc": "white", "ec": "none", "alpha": 0.8, "pad": 1}

plt.rcParams.update(
    {
        "figure.dpi": 110,
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
    }
)


def save(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {name}.png")


def arrow(ax, start, end, color, **kw) -> None:
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops={"arrowstyle": "-|>", "color": color, "lw": 2, **kw},
    )


# --- Weight-space geometry -------------------------------------------------------


def weight_space() -> None:
    """Models as points, updates as arrows; cosine similarity of pairs of arrows."""
    fig, (ax, cax) = plt.subplots(
        1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [1, 1.1]}
    )

    pre = np.array([1.0, 1.0])
    tau_a, tau_b = np.array([2.0, 0.5]), np.array([-0.5, 2.0])
    ft_a, ft_b = pre + tau_a, pre + tau_b
    both = pre + tau_a + tau_b
    arrow(ax, pre, ft_a, BLUE)
    arrow(ax, pre, ft_b, ORANGE)
    arrow(ax, ft_a, both, ORANGE, ls="--")
    arrow(ax, ft_b, both, BLUE, ls="--")
    for p, label, c, off in [
        (pre, "pre-trained\n(1, 1)", "black", (-0.75, -0.45)),
        (ft_a, "fine-tuned on A\n(3, 1.5)", BLUE, (0.1, -0.5)),
        (ft_b, "fine-tuned on B\n(0.5, 3)", ORANGE, (-0.55, 0.2)),
        (both, "pre-trained + both\n(2.5, 3.5)", GREEN, (0.12, 0.05)),
    ]:
        ax.plot(*p, "o", color=c, ms=8, zorder=3)
        ax.text(p[0] + off[0], p[1] + off[1], label, color=c, fontsize=9)
    ax.text(1.75, 0.62, "update A = (2, 0.5)\nlength 2.06", color=BLUE, fontsize=9)
    ax.text(
        -0.1, 2.1, "update B =\n(\u22120.5, 2)\nlength 2.06", color=ORANGE, fontsize=9
    )
    ax.text(1.12, 1.33, "90°", fontsize=9)
    ax.set_xlim(-0.5, 4.3)
    ax.set_ylim(0, 4.2)
    ax.set_aspect("equal")
    ax.set_xlabel("weight 1")
    ax.set_ylabel("weight 2")
    ax.set_title("A model is a point, an update an arrow", loc="left", fontsize=10)

    cases = [
        ("same direction", np.array([1.0, 0.3]), np.array([2.0, 0.6])),
        ("45° apart", np.array([1.0, 0.0]), np.array([1.0, 1.0])),
        ("orthogonal", np.array([1.0, 0.0]), np.array([0.0, 1.0])),
        ("opposite", np.array([1.0, 0.3]), np.array([-1.0, -0.3])),
    ]
    for k, (name, u, v) in enumerate(cases):
        o = np.array([3.0 * k, 0.0])
        arrow(cax, o, o + u, BLUE)
        arrow(cax, o, o + v, ORANGE)
        cos = u @ v / (np.linalg.norm(u) * np.linalg.norm(v))
        cax.text(o[0] + 0.3, -1.25, f"{name}\ncos = {cos:.2f}", ha="center")
    cax.set_xlim(-1.4, 11)
    cax.set_ylim(-1.7, 1.6)
    cax.set_aspect("equal")
    cax.axis("off")
    cax.set_title(
        "Cosine similarity: the angle, whatever the lengths", loc="left", fontsize=10
    )
    save(fig, "weight-space")


def projection() -> None:
    """Split an update into the part along an earlier update and the part orthogonal
    to it (2D), and remove from an update the part inside the plane of two earlier
    ones (3D)."""
    fig = plt.figure(figsize=(11, 4.8))
    ax = fig.add_subplot(1, 2, 1)
    e, u = np.array([3.0, 4.0]), np.array([4.0, 2.0])
    along = (u @ e) / (e @ e) * e
    orth = u - along
    o = np.zeros(2)
    arrow(ax, o, e, GRAY)
    arrow(ax, o, u, BLUE)
    arrow(ax, o, along, ORANGE)
    arrow(ax, along, u, GREEN)
    arrow(ax, o, orth, GREEN, ls="--")
    ue, uo = e / np.linalg.norm(e), orth / np.linalg.norm(orth)
    corner = np.array(
        [along + 0.25 * ue, along + 0.25 * ue + 0.25 * uo, along + 0.25 * uo]
    )
    ax.plot(corner[:, 0], corner[:, 1], color="black", lw=1)
    ax.text(2.3, 4.05, "earlier update e = (3, 4)", color=GRAY)
    ax.text(3.6, 1.6, "new update u = (4, 2)", color=BLUE)
    ax.text(-0.3, 3.45, "part along e\n= 0.8 e = (2.4, 3.2)", color=ORANGE)
    ax.text(1.0, -1.05, "part orthogonal to e = (1.6, \u22121.2)", color=GREEN)
    ax.set_xlim(-0.4, 5.6)
    ax.set_ylim(-1.5, 4.6)
    ax.set_aspect("equal")
    ax.axhline(0, color=LIGHT, lw=0.8, zorder=0)
    ax.axvline(0, color=LIGHT, lw=0.8, zorder=0)
    ax.set_title("2D: u = part along e + part orthogonal", loc="left", fontsize=10)

    ax3 = fig.add_subplot(1, 2, 2, projection="3d")
    xx, yy = np.meshgrid(np.linspace(-0.5, 2.2, 2), np.linspace(-0.5, 2.6, 2))
    ax3.plot_surface(xx, yy, 0 * xx, color=LIGHT, alpha=0.45)
    u3 = np.array([1.0, 2.0, 2.0])
    for vec, c, lab, pos in [
        ((1, 0, 0), GRAY, "e₁", (1.05, -0.15, 0)),
        ((0, 1, 0), GRAY, "e₂", (-0.1, 1.05, 0)),
        (u3, BLUE, "u = (1, 2, 2)", (1.0, 2.0, 2.1)),
        ((1, 2, 0), ORANGE, "in the plane:\n(1, 2, 0)", (1.15, 2.2, 0.0)),
        ((0, 0, 2), GREEN, "orthogonal part:\n(0, 0, 2)", (0.05, -0.2, 2.15)),
    ]:
        ax3.quiver(
            0, 0, 0, vec[0], vec[1], vec[2], color=c, lw=2, arrow_length_ratio=0.12
        )
        ax3.text(pos[0], pos[1], pos[2], lab, color=c, fontsize=9)
    ax3.plot([1, 1], [2, 2], [0, 2], color=GRAY, ls=":")
    ax3.set_xlim(0, 2.2)
    ax3.set_ylim(0, 2.6)
    ax3.set_zlim(0, 2.2)
    ax3.set_xticks([0, 1, 2])
    ax3.set_yticks([0, 1, 2])
    ax3.zaxis.set_ticks([0, 1, 2])
    ax3.set_xlabel("weight 1")
    ax3.set_ylabel("weight 2")
    ax3.set_zlabel("weight 3", labelpad=-2)
    ax3.set_box_aspect(None, zoom=0.85)  # pyright: ignore[reportArgumentType]
    ax3.view_init(elev=18, azim=-60)
    ax3.set_title(
        "3D: earlier updates span a plane;\nkeep only what leaves it", fontsize=10
    )
    save(fig, "projection")


def random_cosines() -> None:
    """Cosine similarity between pairs of random directions, as the number of weights
    grows: the more weights, the closer to orthogonal."""
    rng = np.random.default_rng(11)
    fig, (ax, sax) = plt.subplots(1, 2, figsize=(11, 3.9))
    dims = [3, 10, 100, 1_000, 10_000, 100_000, 1_000_000]
    spread = {}
    samples = {}
    for d in dims:
        pairs = 200 if d == 1_000_000 else 1000
        cos = np.empty(pairs)
        for k in range(pairs):
            a, b = rng.normal(size=d), rng.normal(size=d)
            cos[k] = a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
        spread[d], samples[d] = cos.std(), cos
    bins = np.linspace(-1, 1, 101)
    for d, c in [(3, GRAY), (100, ORANGE), (10_000, BLUE)]:
        ax.hist(
            samples[d],
            bins=bins,
            density=True,
            histtype="step",
            lw=2,
            color=c,
            label=f"{d:,} weights",
        )
    ax.set_xlabel("cosine similarity of two random directions")
    ax.set_ylabel("density")
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    ax.set_title("1,000 random pairs per size", loc="left", fontsize=10)

    d = np.array(dims)
    sax.loglog(d, [spread[k] for k in dims], "o", color=BLUE, label="measured spread")
    sax.loglog(d, 1 / np.sqrt(d), color=GRAY, ls="--", label="1 / √(number of weights)")
    for k in (100, 1_000_000):
        sax.text(k * 1.4, spread[k] * 1.15, f"±{spread[k]:.3f}", fontsize=9)
    sax.set_xlabel("number of weights")
    sax.set_ylabel("spread (standard deviation)\nof the cosine similarity")
    sax.legend(frameon=False, fontsize=9)
    sax.set_title(
        "The spread shrinks as 1/√(number of weights)", loc="left", fontsize=10
    )
    save(fig, "random-cosines")


# --- Loss landscape --------------------------------------------------------------


def toy_surface(w1, w2):
    """Two basins: a wide one around (-1, 0) and a narrow one around (1.6, 0.4)."""
    wide = -1.2 * np.exp(-((w1 + 1.0) ** 2 / 1.4 + w2**2 / 0.9))
    narrow = -1.3 * np.exp(-((w1 - 1.6) ** 2 / 0.12 + (w2 - 0.4) ** 2 / 0.25))
    return 1.4 + wide + narrow + 0.05 * (w1**2 + w2**2)


def landscape_2d() -> None:
    """A two-weight loss surface with two basins; the loss along two straight lines."""
    fig, (ax, lax) = plt.subplots(1, 2, figsize=(11, 4.4))
    g1, g2 = np.meshgrid(np.linspace(-2.6, 2.6, 300), np.linspace(-1.8, 1.8, 300))
    z = toy_surface(g1, g2)
    cs = ax.contourf(g1, g2, z, levels=20, cmap="viridis")
    fig.colorbar(cs, ax=ax, label="loss")
    pts = {"A": (-1.6, 0.35), "B": (-0.45, -0.4), "C": (1.6, 0.4)}
    for name, p in pts.items():
        ax.plot(*p, "o", color="white", ms=8, mec="black")
        ax.text(p[0] + 0.1, p[1] + 0.12, name, color="white", fontweight="bold")
    ax.plot(*zip(pts["A"], pts["B"], strict=True), color="white", lw=2)
    ax.plot(*zip(pts["B"], pts["C"], strict=True), color=RED, lw=2, ls="--")
    ax.set_xlabel("weight 1")
    ax.set_ylabel("weight 2")
    ax.set_title(
        "Loss over two weights: a wide basin and a narrow one", loc="left", fontsize=10
    )

    t = np.linspace(0, 1, 101)
    for (p, q), c, lab in [
        (("A", "B"), BLUE, "A → B (same basin)"),
        (("B", "C"), RED, "B → C (two basins)"),
    ]:
        a, b = np.array(pts[p]), np.array(pts[q])
        path = np.array([toy_surface(*((1 - s) * a + s * b)) for s in t])
        lax.plot(t, path, color=c, lw=2, label=lab)
        ends = (path[0] + path[-1]) / 2
        if p == "B":
            k = path.argmax()
            lax.annotate(
                "",
                xy=(t[k], path[k]),
                xytext=(t[k], ends),
                arrowprops={"arrowstyle": "<->", "color": RED},
            )
            lax.text(t[k] + 0.03, (path[k] + ends) / 2, "barrier", color=RED)
            lax.hlines(ends, 0, 1, color=RED, ls=":", lw=1)
    lax.set_xlabel("position on the straight line (0 = first model, 1 = second)")
    lax.set_ylabel("loss")
    lax.legend(frameon=False, loc="upper left")
    lax.set_title("Loss along the straight line", loc="left", fontsize=10)
    save(fig, "landscape-2d")


H = 32


def mlp_init(rng):
    return [
        rng.normal(0, 1, (1, H)),
        np.zeros(H),
        rng.normal(0, 1 / np.sqrt(H), (H, 1)),
        np.zeros(1),
    ]


def mlp_forward(p, x):
    w1, b1, w2, b2 = p
    h = np.tanh(x @ w1 + b1)
    return h @ w2 + b2, h


def mlp_loss(p, x, y) -> float:
    return float(np.mean((mlp_forward(p, x)[0] - y) ** 2))


def mlp_train(p, x, y, steps, lr, rng, batch=32):
    """Plain stochastic gradient descent on the mean squared error."""
    p = [a.copy() for a in p]
    for _ in range(steps):
        i = rng.choice(len(x), batch, replace=False)
        w2 = p[2]
        out, h = mlp_forward(p, x[i])
        d = 2 * (out - y[i]) / batch
        dh = (d @ w2.T) * (1 - h**2)
        grads = [x[i].T @ dh, dh.sum(0), h.T @ d, d.sum(0)]
        p = [a - lr * g for a, g in zip(p, grads, strict=True)]
    return p


def interpolation_toy() -> None:
    """A real small computation: a one-hidden-layer network (32 units) fitted to a
    curve. Two fine-tunings of one pre-trained network, and two trainings from two
    random starts; then the loss along the straight line between each pair."""
    x = np.linspace(-2, 2, 200)[:, None]
    pretrain_target = np.sin(2 * x)
    task = np.sin(2 * x) + 0.4 * np.cos(4 * x)
    pre = mlp_train(
        mlp_init(np.random.default_rng(1)),
        x,
        pretrain_target,
        20_000,
        0.05,
        np.random.default_rng(2),
    )
    ft = [
        mlp_train(pre, x, task, 20_000, 0.05, np.random.default_rng(s)) for s in (3, 4)
    ]
    rand = [
        mlp_train(
            mlp_init(np.random.default_rng(s)),
            x,
            task,
            20_000,
            0.05,
            np.random.default_rng(s + 1),
        )
        for s in (5, 7)
    ]

    def mix(p, q, t):
        return [(1 - t) * a + t * b for a, b in zip(p, q, strict=True)]

    def flat(p):
        return np.concatenate([a.ravel() for a in p])

    t = np.linspace(0, 1, 41)
    fig, (ax, fax) = plt.subplots(1, 2, figsize=(11, 4.2))
    for pair, c, lab in [
        (ft, BLUE, "fine-tuned twice from one pre-trained network"),
        (rand, RED, "trained twice from two random starts"),
    ]:
        path = [mlp_loss(mix(pair[0], pair[1], s), x, task) for s in t]
        dist = np.linalg.norm(flat(pair[0]) - flat(pair[1]))
        ax.plot(t, path, color=c, lw=2, label=f"{lab}\n(distance apart: {dist:.2f})")
        print(f"  {lab}: ends {path[0]:.4f}, {path[-1]:.4f}; max {max(path):.3f}")
    ax.set_yscale("log")
    ax.set_xlabel("position on the straight line (0 = first model, 1 = second)")
    ax.set_ylabel("mean squared error (log scale)")
    ax.legend(frameon=False, fontsize=9, loc="center left", bbox_to_anchor=(0, 0.62))
    ax.set_title("Loss along the line between two trained models", loc="left")

    fax.plot(x, task, color="black", lw=3, alpha=0.3, label="target curve")
    mid_ft = mlp_forward(mix(ft[0], ft[1], 0.5), x)[0]
    mid_rand = mlp_forward(mix(rand[0], rand[1], 0.5), x)[0]
    fax.plot(x, mid_ft, color=BLUE, lw=2, label="midpoint of the fine-tuned pair")
    fax.plot(x, mid_rand, color=RED, lw=2, label="midpoint of the random-start pair")
    fax.set_xlabel("input")
    fax.set_ylabel("output")
    fax.legend(frameon=False, fontsize=9, loc="lower right")
    fax.set_title("What the two midpoints compute", loc="left")
    save(fig, "interpolation-toy")


# --- Fisher information ----------------------------------------------------------


def curvature() -> None:
    """Sharp and flat losses around a minimum; diagonal Fisher from gradients."""
    fig, (ax, bax) = plt.subplots(1, 2, figsize=(11, 3.9))
    w = np.linspace(-1.2, 1.2, 200)
    for h, c, lab in [(8.0, RED, "sharp: curvature 8"), (0.5, BLUE, "flat: 0.5")]:
        ax.plot(w, 0.5 * h * w**2, color=c, lw=2, label=lab)
        ax.plot([0.5], [0.5 * h * 0.25], "o", color=c)
        ax.text(0.56, 0.5 * h * 0.25 + 0.25, f"+{0.5 * h * 0.25:g}", color=c)
    ax.axvline(0.5, color=GRAY, ls=":", lw=1)
    ax.text(0.52, 5.2, "move the weight by 0.5", color=GRAY, fontsize=9)
    ax.set_ylim(0, 6)
    ax.set_xlabel("weight, measured from its trained value")
    ax.set_ylabel("loss increase")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("Same move, different cost", loc="left", fontsize=10)

    # A linear model y = w1 x1 + w2 x2 trained with squared error: the gradient
    # of the output with respect to w_j is x_j, so the diagonal Fisher of w_j is
    # the mean of x_j squared over the inputs.
    x = np.array([[2.0, 0.0], [-1.0, 0.1], [3.0, 0.0], [-2.0, -0.1]])
    sq = x**2
    pos = np.arange(len(x))
    width = 0.38
    bax.bar(pos - width / 2, sq[:, 0], width, color=RED, label="weight 1")
    bax.bar(pos + width / 2, sq[:, 1], width, color=BLUE, label="weight 2")
    for j, c in ((0, RED), (1, BLUE)):
        m = sq[:, j].mean()
        bax.axhline(m, color=c, ls="--", lw=1)
        bax.text(3.55, m + 0.2, f"mean {m:g}", color=c, ha="right", fontsize=9)
    bax.set_xticks(pos, [f"input {i + 1}" for i in pos])
    bax.set_ylim(0, 10)
    bax.set_ylabel("squared gradient of the output")
    bax.legend(frameon=False, loc="upper left")
    bax.set_title("Importance = mean squared gradient", loc="left", fontsize=10)
    save(fig, "curvature")


def fisher_uses() -> None:
    """Two uses of a diagonal Fisher on quadratic losses: merging two models
    (left) and protecting an earlier task while learning a new one (right)."""
    fig, (ax, rax) = plt.subplots(1, 2, figsize=(11, 4.8))
    g1, g2 = np.meshgrid(np.linspace(-0.5, 3.5, 300), np.linspace(-1, 3, 300))
    ta, fa = np.array([1.0, 2.0]), np.array([9.0, 1.0])
    tb, fb = np.array([3.0, 0.0]), np.array([1.0, 9.0])

    def quad(t, f):
        return 0.5 * (f[0] * (g1 - t[0]) ** 2 + f[1] * (g2 - t[1]) ** 2)

    levels = [0.5, 2, 4.5]
    ax.contour(g1, g2, quad(ta, fa), levels=levels, colors=BLUE)
    ax.contour(g1, g2, quad(tb, fb), levels=levels, colors=ORANGE)
    avg = (ta + tb) / 2
    fm = (fa * ta + fb * tb) / (fa + fb)
    for p, c, lab, off in [
        (ta, BLUE, "model A (1, 2)\nimportance (9, 1)", (0.1, 0.25)),
        (tb, ORANGE, "model B (3, 0)\nimportance (1, 9)", (-0.4, -0.75)),
        (avg, GRAY, "simple average (2, 1)\ntotal loss 10", (0.12, 0.05)),
        (fm, GREEN, "Fisher merge (1.2, 0.2)\ntotal loss 3.6", (-0.6, -0.65)),
    ]:
        ax.plot(*p, "o", color=c, ms=8, zorder=3)
        ax.text(p[0] + off[0], p[1] + off[1], lab, color=c, fontsize=9, bbox=BOX)
    ax.set_aspect("equal")
    ax.set_xlabel("weight 1")
    ax.set_ylabel("weight 2")
    ax.set_title("Merging: weigh each weight by its importance", loc="left")

    h1, h2 = np.meshgrid(np.linspace(-0.5, 2.6, 300), np.linspace(-0.5, 2.6, 300))
    fa2, tb2 = np.array([10.0, 0.5]), np.array([2.0, 2.0])
    la = 0.5 * (fa2[0] * h1**2 + fa2[1] * h2**2)
    lb = 0.5 * ((h1 - tb2[0]) ** 2 + (h2 - tb2[1]) ** 2)
    rax.contour(h1, h2, la, levels=[0.25, 1, 2.5, 5], colors=BLUE)
    rax.contour(h1, h2, lb, levels=[0.25, 1, 2.5], colors=ORANGE)
    sols = [
        (tb2, RED, "new task only"),
        (tb2 / (1 + 5), GRAY, "same penalty on every weight"),
        (tb2 / (1 + fa2), GREEN, "penalty weighted by Fisher"),
    ]
    rax.plot(0, 0, "o", color=BLUE, ms=8)
    rax.text(0.07, -0.3, "after task A (0, 0)", color=BLUE, fontsize=9)
    rax.text(1.6, 2.35, "best for task B", color=ORANGE, fontsize=9)
    for p, c, lab in sols:
        a_loss = 0.5 * (fa2 @ p**2)
        b_loss = 0.5 * np.sum((p - tb2) ** 2)
        arrow(rax, (0, 0), p, c)
        rax.plot(*p, "o", color=c, ms=7)
        print(f"  {lab}: {p.round(3)} loss A {a_loss:.2f} loss B {b_loss:.2f}")
        rax.text(
            p[0] + 0.08,
            p[1] - 0.05,
            f"{lab}\nloss A {a_loss:.2f}, loss B {b_loss:.2f}",
            color=c,
            fontsize=8.5,
            va="top" if c == RED else "center",
            bbox=BOX,
        )
    rax.set_aspect("equal")
    rax.set_xlabel("weight 1 (important for A)")
    rax.set_ylabel("weight 2 (unimportant for A)")
    rax.set_title("Regularization: anchor the important weights", loc="left")
    save(fig, "fisher-uses")


# --- Task arithmetic -------------------------------------------------------------


def task_vector_operations() -> None:
    """The worked example: two task vectors, their sum, a scaled sum, a negation."""
    fig, ax = plt.subplots(figsize=(7.4, 5.6))
    pre = np.array([1.0, 1.0])
    ta, tb = np.array([2.0, 0.5]), np.array([-0.5, 2.0])
    arrow(ax, pre, pre + ta, BLUE)
    arrow(ax, pre, pre + tb, ORANGE)
    arrow(ax, pre, pre + ta + tb, GREEN)
    arrow(ax, pre, pre - ta, RED)
    for lam in (0.5,):
        p = pre + lam * (ta + tb)
        ax.plot(*p, "s", color=GREEN, ms=9, zorder=3)
        ax.text(p[0] + 0.12, p[1] - 0.15, "λ = 0.5: (1.75, 2.25)\n= average of A and B")
    for p, lab, c, off in [
        (pre, "pre-trained (1, 1)", "black", (0.1, -0.35)),
        (pre + ta, "A: (3, 1.5)", BLUE, (0.1, -0.3)),
        (pre + tb, "B: (0.5, 3)", ORANGE, (-0.9, 0.15)),
        (pre + ta + tb, "λ = 1: (2.5, 3.5)", GREEN, (0.1, 0.05)),
        (pre - ta, "negate A: (\u22121, 0.5)", RED, (-0.2, -0.4)),
    ]:
        ax.plot(*p, "o", color=c, ms=8, zorder=3)
        ax.text(p[0] + off[0], p[1] + off[1], lab, color=c)
    ax.set_xlim(-1.7, 4.3)
    ax.set_ylim(-0.2, 4.0)
    ax.set_aspect("equal")
    ax.set_xlabel("weight 1")
    ax.set_ylabel("weight 2")
    ax.set_title("Adding, scaling and negating task vectors", loc="left")
    save(fig, "task-vector-operations")


def ta_published() -> None:
    """Published numbers: how close adding task vectors gets (ilharco2023editing), and
    task addition from a pre-trained start versus random starts (ortizjimenez2023task).
    """
    fig, (ax, bax) = plt.subplots(1, 2, figsize=(11, 4))
    names = [
        "one fine-tuned\nmodel per task",
        "sum of\n2 task vectors",
        "sum of\n8 task vectors",
        "one model trained\non all 8 together",
    ]
    vals = [100, 98.9, 91.2, 99.4]
    bars = ax.bar(names, vals, color=[GRAY, BLUE, BLUE, GREEN])
    for b, v in zip(bars, vals, strict=True):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.3, f"{v}", ha="center")
    ax.set_ylim(85, 102)
    ax.set_ylabel("normalized accuracy (%)")
    ax.set_title(
        "Adding task vectors, 8 image tasks\n(ilharco2023editing)",
        loc="left",
        fontsize=10,
    )
    ax.tick_params(axis="x", labelsize=8.5)

    x = np.arange(2)
    before, after = [48.4, 5.3], [71.4, 5.5]
    bax.bar(x - 0.2, before, 0.4, color=GRAY, label="start (no task vector)")
    bax.bar(x + 0.2, after, 0.4, color=BLUE, label="start + sum of 8 task vectors")
    for xi, b, a in zip(x, before, after, strict=True):
        bax.text(xi - 0.2, b + 1, f"{b}", ha="center")
        bax.text(xi + 0.2, a + 1, f"{a}", ha="center")
    bax.text(
        1, 14, "each random-start model\non its own task: 48.5", ha="center", fontsize=9
    )
    bax.set_xticks(x, ["pre-trained start", "random start"])
    bax.set_ylim(0, 80)
    bax.set_ylabel("average accuracy on 8 tasks (%)")
    bax.legend(frameon=False, loc="upper right", fontsize=9)
    bax.set_title(
        "It needs a pre-trained start\n(ortizjimenez2023task, ViT-B/32)",
        loc="left",
        fontsize=10,
    )
    save(fig, "ta-published")


# --- Model merging ---------------------------------------------------------------


def merging_methods() -> None:
    """Published numbers: one set of 8, 14 and 20 image tasks, one backbone, several
    merging rules (Marczak et al., 2025, Table 1, CLIP ViT-B/16)."""
    fig, ax = plt.subplots(figsize=(9, 4.6))
    n = [8, 14, 20]
    rows = [
        ("fine-tuned, one model per task", [94.6, 92.8, 93.2], "black", "--"),
        ("Iso-CTS", [91.1, 86.4, 82.4], GREEN, "-"),
        ("Iso-C", [90.6, 84.8, 79.6], GREEN, ":"),
        ("TSV-M", [89.0, 84.6, 80.6], PURPLE, "-"),
        ("TIES", [79.7, 73.2, 68.2], ORANGE, "-"),
        ("task arithmetic", [75.4, 70.5, 65.8], BLUE, "-"),
        ("weight averaging", [72.2, 69.5, 65.3], GRAY, "-"),
        ("pre-trained (zero-shot)", [55.3, 61.3, 59.7], "black", ":"),
    ]
    shift = {
        "Iso-CTS": 0.9,
        "Iso-C": -1.4,
        "task arithmetic": 0.9,
        "weight averaging": -1,
    }
    for name, vals, c, ls in rows:
        ax.plot(n, vals, ls, color=c, marker="o", lw=2)
        y = vals[-1] + shift.get(name, 0)
        ax.text(20.4, y, f"{name} ({vals[-1]})", color=c, va="center", fontsize=9)
    ax.set_xticks(n)
    ax.set_xlim(7, 27.5)
    ax.set_xlabel("number of tasks merged")
    ax.set_ylabel("average accuracy (%)")
    ax.set_title(
        "Merging rules on the same tasks (Marczak et al., 2025, Table 1)",
        loc="left",
        fontsize=10,
    )
    save(fig, "merging-methods")


# --- Interference reduction ------------------------------------------------------

TAU = np.array(
    [
        [0.5, -0.1, 0.4, 0.05, -0.3, 0.02],
        [0.3, 0.6, -0.5, 0.02, 0.1, -0.04],
        [-0.2, 0.4, 0.3, -0.6, 0.05, 0.03],
    ]
)


def ties_steps(tau: np.ndarray, keep: int):
    """TIES: trim each task vector to its `keep` largest entries, elect a sign per
    weight, average the entries that agree with it."""
    trimmed = np.zeros_like(tau)
    for t, row in enumerate(tau):
        top = np.argsort(-np.abs(row))[:keep]
        trimmed[t, top] = row[top]
    sign = np.sign(trimmed.sum(0))
    agree = (np.sign(trimmed) == sign) & (trimmed != 0)
    merged = np.where(agree, trimmed, 0).sum(0) / np.maximum(agree.sum(0), 1)
    return trimmed, sign, merged


def ties_figure() -> None:
    """The worked example of TIES, step by step, against the plain sum and average."""
    trimmed, sign, merged = ties_steps(TAU, keep=3)
    panels = [
        ("1. task vectors", TAU),
        ("2. trimmed (top 3 of 6 kept)", trimmed),
        (
            "3-4. elected sign, disjoint mean",
            np.vstack([sign, merged]),
        ),
        ("for comparison", np.vstack([TAU.sum(0), TAU.mean(0)])),
    ]
    ylabels = [
        ["task 1", "task 2", "task 3"],
        ["task 1", "task 2", "task 3"],
        ["sign", "TIES"],
        ["sum", "average"],
    ]
    fig, axes = plt.subplots(
        1, 4, figsize=(14, 2.9), gridspec_kw={"width_ratios": [1, 1, 1, 1]}
    )
    for ax, (title, m), yl in zip(axes, panels, ylabels, strict=True):
        shade = m.copy()
        if title.startswith("3"):
            shade[0] *= 0.4  # signs are ±1: lighter, so the text stays readable
        ax.imshow(shade, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
        for (i, j), v in np.ndenumerate(m):
            txt = "0" if v == 0 else f"{v:+.2f}".rstrip("0").rstrip(".")
            if 0 < abs(v) < 0.005:
                txt = "≈0"
            if title.startswith("3") and i == 0:
                txt = {1: "+", -1: "\u2212", 0: "0"}[int(v)]
            ax.text(j, i, txt, ha="center", va="center", fontsize=8.5)
        ax.set_xticks(range(6), [f"w{k + 1}" for k in range(6)])
        ax.set_yticks(range(len(yl)), yl)
        ax.set_title(title, loc="left", fontsize=10)
        for s in ax.spines.values():
            s.set_visible(False)
    save(fig, "ties-steps")


def dare_figure() -> None:
    """DARE on 1,000 small weight changes: the output change it causes, over 5,000
    random drops, for three drop rates; the average stays put, the spread grows."""
    rng = np.random.default_rng(23)
    delta = rng.normal(0.0, 0.001, 1000)
    x = rng.normal(0.0, 1.0, 1000)
    exact = float(delta @ x)
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    for p, c in [(0.5, BLUE), (0.9, ORANGE), (0.99, RED)]:
        keep = rng.random((5000, 1000)) >= p
        out = (keep * delta / (1 - p)) @ x
        ax.hist(
            out,
            bins=80,
            histtype="step",
            lw=2,
            color=c,
            density=True,
            label=f"drop {p:.0%}: mean {out.mean():+.4f}, spread ±{out.std():.4f}",
        )
    ax.axvline(exact, color="black", ls="--", lw=1.5)
    ax.text(exact, ax.get_ylim()[1] * 0.92, f"  without dropping: {exact:+.4f}")
    ax.set_xlabel("change in one output caused by the (dropped and rescaled) update")
    ax.set_ylabel("density")
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.set_title("DARE keeps the output right on average", loc="left", fontsize=10)
    save(fig, "dare")


def spectrum_figure() -> None:
    """Singular values of a sum of task matrices (task arithmetic) and after Iso-C:
    eight synthetic tasks, three of which share one direction."""
    rng = np.random.default_rng(31)
    m = 64
    shared = rng.normal(size=(m, 1)), rng.normal(size=(1, m))
    tasks = []
    for t in range(8):
        own = sum(
            np.outer(rng.normal(size=m), rng.normal(size=m)) * s for s in (0.6, 0.3)
        )
        if t < 3:
            own = own + 1.5 * shared[0] @ shared[1]
        tasks.append(own / np.linalg.norm(own))
    total = sum(tasks)
    s = np.linalg.svd(total, compute_uv=False)
    s = s[s > 1e-9 * s[0]]  # keep the rank r of the sum
    iso = np.full_like(s, s.mean())
    k = np.arange(1, len(s) + 1)
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    ax.bar(k, s, color=BLUE, label="task arithmetic: sum of the 8 task matrices")
    ax.plot(
        k, iso, color=GREEN, lw=3, label=f"Iso-C: all set to their mean, {s.mean():.2f}"
    )
    ax.set_xlim(0, 18)
    ax.set_xlabel("singular direction, from strongest")
    ax.set_ylabel("singular value")
    ax.legend(frameon=False)
    ax.set_title(
        "One shared direction dominates the sum; Iso-C flattens it", loc="left"
    )
    save(fig, "spectrum")


def tsv_example() -> None:
    """The TSV worked example: two singular directions 53° apart, made orthogonal by
    the closest orthonormal pair (whitening)."""
    u = np.array([[1.0, 0.6], [0.0, 0.8]])
    p_, _, qt = np.linalg.svd(u)
    w = p_ @ qt
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    o = np.zeros(2)
    for k, c in [(0, BLUE), (1, ORANGE)]:
        arrow(ax, o, u[:, k], c, ls="--")
        arrow(ax, o, w[:, k], c)
    ax.text(1.0, 0.07, "u₁ (1, 0)", color=BLUE)
    ax.text(0.45, 0.86, "u₂ (0.6, 0.8)", color=ORANGE)
    ax.text(0.92, -0.42, f"({w[0, 0]:.2f}, {w[1, 0]:.2f})", color=BLUE)
    ax.text(0.05, 1.02, f"({w[0, 1]:.2f}, {w[1, 1]:.2f})", color=ORANGE)
    ax.set_xlim(-0.2, 1.5)
    ax.set_ylim(-0.6, 1.2)
    ax.set_aspect("equal")
    ax.set_title("53° apart (dashed) → 90° apart (solid)", loc="left", fontsize=10)
    print("  TSV whitened:", w.round(4))
    save(fig, "tsv-example")


# --- Continual merging -----------------------------------------------------------


def continual_scaling() -> None:
    """Merging one model at a time with random, nearly orthogonal task vectors of
    equal length: how far the merged model drifts from the pre-trained one, and how
    much each task weighs in the end."""
    rng = np.random.default_rng(41)
    d, n = 100_000, 20
    taus = rng.normal(size=(n, d))
    taus /= np.linalg.norm(taus, axis=1, keepdims=True)
    fig, (ax, wax) = plt.subplots(1, 2, figsize=(11, 4))
    steps = np.arange(1, n + 1)
    cumsum = np.cumsum(taus, axis=0)
    rules = [
        ("add each with λ = 1 (plain sum)", cumsum, RED),
        ("running average (1/t)", cumsum / steps[:, None], BLUE),
        ("sum divided by √t", cumsum / np.sqrt(steps)[:, None], GREEN),
    ]
    for name, merged, c in rules:
        ax.plot(steps, np.linalg.norm(merged, axis=1), color=c, lw=2, label=name)
    ax.set_xlabel("models merged so far, t")
    ax.set_ylabel("distance from the pre-trained model\n(1 = one task vector)")
    ax.set_xticks([1, 5, 10, 15, 20])
    ax.legend(frameon=False, fontsize=9)
    ax.set_title("How far the merged model drifts", loc="left", fontsize=10)

    k = np.arange(1, 11)
    wax.bar(k - 0.2, np.full(10, 0.1), 0.4, color=BLUE, label="running average (1/t)")
    eta = 0.3
    ema = eta * (1 - eta) ** (10 - k)
    ema[0] = (1 - eta) ** 9
    wax.bar(k + 0.2, ema, 0.4, color=ORANGE, label="fixed share 0.3 for each newcomer")
    wax.set_xticks(k)
    wax.set_xlabel("task, in order of arrival")
    wax.set_ylabel("weight in the final merged model")
    wax.legend(frameon=False, fontsize=9)
    wax.set_title("After 10 tasks: who still counts", loc="left", fontsize=10)
    save(fig, "continual-scaling")


def continual_published() -> None:
    """Published numbers: continual merging rules on streams of 8, 14 and 20 image
    tasks, CLIP ViT-B/32 (lin2026unlocking, Table 1)."""
    fig, ax = plt.subplots(figsize=(9, 4.6))
    n = [8, 14, 20]
    rows = [
        ("one fine-tuned model per task", [90.4, 89.3, 89.8], "black", "--"),
        ("ODE-M (uses 1,024 past samples)", [79.6, 74.1, 67.1], PURPLE, "-"),
        ("sequential fine-tuning (1 run)", [79.8, 67.4, 62.6], BROWN, ":"),
        ("OPCM", [75.5, 71.9, 65.7], GREEN, "-"),
        ("continual task arithmetic", [67.5, 66.5, 60.6], BLUE, "-"),
        ("running average", [66.3, 65.4, 61.1], GRAY, "-"),
        ("continual TIES", [49.0, 66.2, 59.9], ORANGE, "-"),
    ]
    offsets = {
        "ODE-M (uses 1,024 past samples)": 0.6,
        "OPCM": -0.4,
        "sequential fine-tuning (1 run)": 0.3,
        "running average": 0.3,
        "continual task arithmetic": -0.7,
        "continual TIES": -1.5,
    }
    for name, vals, c, ls in rows:
        ax.plot(n, vals, ls, color=c, marker="o", lw=2)
        y = vals[-1] + offsets.get(name, 0)
        ax.text(20.4, y, f"{name} ({vals[-1]})", color=c, va="center", fontsize=9)
    ax.set_xticks(n)
    ax.set_xlim(7, 29)
    ax.set_xlabel("number of tasks in the stream")
    ax.set_ylabel("average accuracy at the end (%)")
    ax.set_title(
        "Merging a stream of image tasks, one model at a time (lin2026unlocking)",
        loc="left",
        fontsize=10,
    )
    save(fig, "continual-published")


if __name__ == "__main__":
    weight_space()
    projection()
    random_cosines()
    landscape_2d()
    interpolation_toy()
    curvature()
    fisher_uses()
    task_vector_operations()
    ta_published()
    merging_methods()
    ties_figure()
    dare_figure()
    spectrum_figure()
    tsv_example()
    continual_scaling()
    continual_published()
