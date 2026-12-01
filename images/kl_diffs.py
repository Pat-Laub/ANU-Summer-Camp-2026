import sys
import numpy as np, pandas as pd, torch, matplotlib.pyplot as plt
from scipy.stats import norm
from drn import GLM, DRN
import lightning as L
plt.rcParams.update({"xtick.labelsize": 14, "ytick.labelsize": 14, "font.family": "serif",
                     "mathtext.fontset": "dejavuserif", "savefig.transparent": True})
COLOURS = ["#91CCCC", "#FF8FA9", "#CC91BC", "#3F9999", "#A5FFB8"]

L.seed_everything(1)
rng = np.random.default_rng(1)
n = 1000
X = pd.DataFrame(rng.uniform(0, 1, (n, 2)), columns=["X1", "X2"])
def true_sd(X): return 0.25 + 0.6 * ((X.X1 - 0.5) ** 2 + (X.X2 - 0.5) ** 2)
y = pd.Series(rng.normal(0, true_sd(X)), name="Y")
idx = rng.permutation(n); tr, va = idx[:800], idx[800:]

glm = GLM("gaussian").fit(X.iloc[tr], y.iloc[tr])
cut = np.concatenate([[-5.0], np.arange(-1.5, 1.5001, 0.05), [5.0]])
x0 = pd.DataFrame({"X1": [0.5], "X2": [0.5]})
grid = np.linspace(-1.25, 1.25, 1000)

def fit(alpha, epochs):
    m = DRN(glm, cutpoints=list(cut), hidden_size=128, num_hidden_layers=2,
            kl_alpha=alpha, baseline_start=True, learning_rate=2e-3)
    return m.fit(X.iloc[tr], y.iloc[tr], X.iloc[va], y.iloc[va],
                 epochs=epochs, patience=epochs, batch_size=64)

alphas = [(0.0, r"No penalty: $\alpha = 0$"),
          (float(sys.argv[1]) if len(sys.argv) > 1 else 5e-2, None),
          (1e4, r"Infinite penalty: $\alpha \to \infty$")]
fig, axes = plt.subplots(1, 3, figsize=(12, 6.2), sharey=True)
for ax, (a, title) in zip(axes, alphas):
    m = fit(a, 1000 if a == 0 else 300)
    with torch.no_grad():
        dens = m.predict(x0).prob(torch.tensor(grid, dtype=torch.float32).unsqueeze(-1)).squeeze().numpy()
        base = glm.predict(x0).log_prob(torch.tensor(grid, dtype=torch.float32).unsqueeze(-1)).exp().squeeze().numpy()
    ax.plot(grid, base, "k", lw=2.5, label="Baseline (GLM)")
    ax.plot(grid, dens, color=COLOURS[3], lw=2.5, label="DRN")
    ax.plot(grid, norm.pdf(grid, 0, 0.25), color=COLOURS[1], lw=2.5, label="True")
    ax.set_title(title or rf"KL penalty: $\alpha = {a:g}$", fontsize=19)
    ax.set_xlim(-1.25, 1.25); ax.set_ylim(0, 1.85); ax.set_xlabel("$y$", fontsize=18)
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel(r"$f(y \mid \mathbf{x})$", fontsize=18)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=3, frameon=False, fontsize=18)
fig.savefig(sys.argv[2] if len(sys.argv) > 2 else "images/kl-diffs.png", dpi=200)
