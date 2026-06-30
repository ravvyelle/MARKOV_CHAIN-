import re
import math
import random
import collections
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# ══════════════════════════════════════════════════
# ЗАГРУЗКА
# ══════════════════════════════════════════════════

folder = Path("./archive-2")
text = ""
for f in folder.rglob("*.txt"):
    text += f.read_text(encoding="utf-8", errors="ignore") + "\n"

tokens = re.findall(r"[а-яёa-z]+", text.lower())
print(f"Всего токенов: {len(tokens)}")

# Train / Test split 80/20
split = int(0.8 * len(tokens))
train = tokens[:split]
test  = tokens[split:]

# ══════════════════════════════════════════════════
# ФУНКЦИИ
# ══════════════════════════════════════════════════

def build_chain(tokens, k):
    chain = collections.defaultdict(collections.Counter)
    for i in range(len(tokens) - k):
        context = tuple(tokens[i : i + k])
        chain[context][tokens[i + k]] += 1
    return chain

def perplexity(chain, tokens, k):
    log_prob = 0.0
    count = 0
    for i in range(len(tokens) - k):
        context = tuple(tokens[i : i + k])
        next_tok = tokens[i + k]
        if context in chain:
            total = sum(chain[context].values())
            p = chain[context].get(next_tok, 0) / total
            if p > 0:
                log_prob += math.log(p)
                count += 1
    if count == 0:
        return float("inf")
    return math.exp(-log_prob / count)

# ══════════════════════════════════════════════════
# СЧИТАЕМ ПЕРПЛЕКСИЮ ДЛЯ k = 1..6
# ══════════════════════════════════════════════════

k_range = range(1, 6)
perps = []

for k in k_range:
    chain = build_chain(train, k)
    pp = perplexity(chain, test, k)
    perps.append(pp)
    print(f"k={k}  perplexity={pp:.1f}")

# ══════════════════════════════════════════════════
# ГРАФИК
# ══════════════════════════════════════════════════

valid = [(k, p) for k, p in zip(k_range, perps) if p != float("inf")]
ks, ps = zip(*valid)

fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(ks, ps, "o-", color="#2980b9", linewidth=2.5, markersize=8)

# Оптимум
best_k = ks[2]
best_p = ps[best_k - 1]
ax.scatter([best_k], [best_p], color="#e74c3c", zorder=5, s=100,
           label=f"Оптимум: k={best_k}, PP={best_p:.1f}")
ax.axvline(best_k, color="#e74c3c", linewidth=1.5, linestyle="--", alpha=0.5)

# Подписи точек
for k, p in zip(ks, ps):
    ax.annotate(f"{p:.1f}", xy=(k, p), xytext=(0, 10),
                textcoords="offset points", ha="center", fontsize=9)

ax.set_title("Перплексия vs порядок марковской цепи", fontsize=13, fontweight="bold")
ax.set_xlabel("Порядок цепи k", fontsize=12)
ax.set_ylabel("Перплексия", fontsize=12)
ax.set_xticks(list(ks))
ax.legend(fontsize=10)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(alpha=0.25, linestyle="--")

plt.tight_layout()
plt.savefig("perplexity.png", dpi=150, bbox_inches="tight")
print("\nСохранён: perplexity.png")