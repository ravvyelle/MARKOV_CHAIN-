import numpy as np
import matplotlib.pyplot as plt
import collections
from pathlib import Path
import json
import random

folder = Path("./archive-2")
idx = Path("./index.json")
K = 3

if idx.is_file():
    d = json.loads(idx.read_text())
    chain = {tuple(k.split("|||")): v for k, v in d['words'].items()}
    print("Загружен файл index.json")


def entropy(chain, temperature, n_samples=1000):

    keys = list(chain.keys())
    entropies = []
    for _ in range(n_samples):
        key = random.choice(keys)
        candidates = chain[key]
        counter = collections.Counter(candidates)
        counts = np.array(list(counter.values()), dtype=float)
        weights = counts ** (1.0 / temperature)
        weights /= weights.sum()
        h = -np.sum(weights * np.log2(weights + 1e-10))
        entropies.append(h)
    return np.mean(entropies)


temperatures = [round(t, 2) for t in np.arange(0.1, 5.01, 0.01)]
entropies = []

for T in temperatures:
    h = entropy(chain, T)
    entropies.append(h)
    print(f"T={T}  entropy={h:.3f} бит")

fig, ax = plt.subplots(figsize=(9, 5))
ax.scatter(temperatures, entropies, color="#2980b9", s=10, alpha=0.6, label="Энтропия")


coeffs = np.polyfit(temperatures, entropies, 1)
fit_line = np.poly1d(coeffs)
x_fit = np.linspace(min(temperatures), max(temperatures), 200)
ax.plot(x_fit, fit_line(x_fit), color="#e74c3c", linewidth=2,
        label=f"Линейный фит: y = {coeffs[0]:.3f}x + {coeffs[1]:.3f}")

ax.axvline(1.0, color="black", linewidth=1.5, linestyle="--",
           alpha=0.4, label="T=1.0 (baseline)")
ax.set_xlabel("Температура T", fontsize=12)
ax.set_ylabel("Средняя энтропия (бит)", fontsize=12)
ax.legend(fontsize=10)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(alpha=0.25, linestyle="--")
plt.tight_layout()
plt.savefig("temperature.png", dpi=150)
print("Сохранён: temperature.png")