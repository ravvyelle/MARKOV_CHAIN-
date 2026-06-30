import random
import collections
import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

idx = Path("./index.json")
d = json.loads(idx.read_text())

chains = {}
for k_str, words in d['chains'].items():
    k_int = int(k_str)
    chains[k_int] = {tuple(key.split("|||")): v for key, v in words.items()}

K_MAX = max(chains.keys())


coverage = {}
for k in range(1, K_MAX + 1):
    keys = list(chains[k].keys())
    coverage[k] = len(keys)

x = list(range(1, K_MAX + 1))
y = [coverage[k] for k in x]

fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(x, y, color="#2980b9", alpha=0.85, edgecolor="white")
for i, v in enumerate(y):
    ax.text(x[i], v + max(y)*0.01, f"{v:,}", ha="center", fontsize=9)

ax.set_xlabel("Порядок цепи k", fontsize=12)
ax.set_ylabel("Число уникальных контекстов", fontsize=12)
ax.set_xticks(x)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="y", alpha=0.25, linestyle="--")
plt.tight_layout()
plt.savefig("backoff.png", dpi=150)
print("Сохранён: backoff.png")