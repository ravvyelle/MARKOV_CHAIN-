import re
import random
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np


folder = Path("./archive-2")

by_genre  = {}
by_author = {}
all_lines = []

for genre_dir in sorted(folder.iterdir()):
    if not genre_dir.is_dir():
        continue
    genre = genre_dir.name
    for author_dir in sorted(genre_dir.iterdir()):
        if not author_dir.is_dir():
            continue
        author = author_dir.name
        lines = []
        for f in author_dir.rglob("*.txt"):
            raw = f.read_text(encoding="utf-8", errors="ignore").splitlines()
            lines.extend(random.sample(raw, min(200, len(raw))))
        if lines:
            by_genre.setdefault(genre, []).extend(lines)
            by_author.setdefault(author, []).extend(lines)
            all_lines.extend(lines)

by_genre  = {k: "\n".join(v) for k, v in by_genre.items()}
by_author = {k: "\n".join(v) for k, v in by_author.items()}
full_text = "\n".join(all_lines)

print(f"Жанры:  {list(by_genre.keys())}")
print(f"Авторы: {list(by_author.keys())}")


def get_words(text):
    return re.findall(r"[а-яёa-z]+", text.lower())

def word_lengths(text):
    return [len(w) for w in get_words(text)]

def sent_lengths(text):
    sents = re.split(r"[.!?]+", text)
    return [len(get_words(s)) for s in sents if get_words(s)]

BAR_COLORS = ["#e74c3c","#e67e22","#f1c40f","#27ae60",
              "#1abc9c","#2980b9","#8e44ad","#2c3e50",
              "#e91e63","#00bcd4","#ff5722","#795548",
              "#607d8b","#4caf50","#ff9800","#9c27b0",
              "#3f51b5","#009688","#f44336","#cddc39"]

LINE_COLORS = ["#e74c3c","#2980b9","#27ae60","#8e44ad",
               "#e67e22","#16a085","#2c3e50","#e91e63"]


def plot_overall(text, filename):
    wl = word_lengths(text)
    sl = sent_lengths(text)
    wl_mean, wl_med = np.mean(wl), np.median(wl)
    sl_mean, sl_med = np.mean(sl), np.median(sl)

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    # Длины слов
    counts, edges = np.histogram(wl, bins=range(1, 22), density=True)
    centers = list(range(1, 21))
    axes[0].bar(centers, counts, color="#2980b9",
                edgecolor="white", linewidth=0.8, alpha=0.85)
    axes[0].axvline(wl_mean, color="black", linewidth=2, linestyle="--",
                    label=f"Среднее: {wl_mean:.2f}")
    axes[0].axvline(wl_med,  color="black", linewidth=2, linestyle=":",
                    label=f"Медиана: {int(wl_med)}")
    axes[0].set_title("Распределение длин слов", fontsize=13, fontweight="bold")
    axes[0].set_xlabel("Длина слова (букв)", fontsize=11)
    axes[0].set_ylabel("Плотность", fontsize=11)
    axes[0].set_xticks(centers)
    axes[0].legend(fontsize=10)
    axes[0].spines["top"].set_visible(False)
    axes[0].spines["right"].set_visible(False)
    axes[0].grid(axis="y", alpha=0.25, linestyle="--")

    # Длины предложений
    sl_cap = [min(s, 80) for s in sl]
    n, edges2, patches = axes[1].hist(sl_cap, bins=20, density=True,
                                      color="#e67e22", edgecolor="white",
                                      linewidth=0.8, alpha=0.85)
    axes[1].axvline(sl_mean, color="black", linewidth=2, linestyle="--",
                    label=f"Среднее: {sl_mean:.1f}")
    axes[1].axvline(sl_med,  color="black", linewidth=2, linestyle=":",
                    label=f"Медиана: {int(sl_med)}")
    axes[1].set_title("Распределение длин предложений", fontsize=13, fontweight="bold")
    axes[1].set_xlabel("Длина предложения (слов)", fontsize=11)
    axes[1].set_ylabel("Плотность", fontsize=11)
    axes[1].legend(fontsize=10)
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)
    axes[1].grid(axis="y", alpha=0.25, linestyle="--")

    fig.suptitle("EDA — общий анализ корпуса", fontsize=15, fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Сохранён: {filename}")

# ══════════════════════════════════════════════════
# PNG 2 и 3 — ПО ЖАНРАМ / ПО АВТОРАМ (линии)
# ══════════════════════════════════════════════════

def plot_by_group(data_dict, colors, suptitle, filename):
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    for (label, text), color in zip(data_dict.items(), colors):
        wl = word_lengths(text)
        sl = sent_lengths(text)

        counts, edges = np.histogram(wl, bins=range(1, 22), density=True)
        centers = [(edges[i]+edges[i+1])/2 for i in range(len(edges)-1)]
        axes[0].plot(centers, counts, "o-", color=color, linewidth=2,
                     markersize=4, alpha=0.85,
                     label=f"{label} (μ={np.mean(wl):.1f})")

        sl_cap = [min(s, 60) for s in sl]
        counts, edges = np.histogram(sl_cap, bins=20, density=True)
        centers = [(edges[i]+edges[i+1])/2 for i in range(len(edges)-1)]
        axes[1].plot(centers, counts, "o-", color=color, linewidth=2,
                     markersize=4, alpha=0.85,
                     label=f"{label} (μ={np.mean(sl):.1f})")

    for ax, title, xlabel in zip(
        axes,
        ["Длина слова", "Длина предложения"],
        ["Длина слова (букв)", "Длина предложения (слов)"]
    ):
        ax.set_title(title, fontsize=13, fontweight="bold")
        ax.set_xlabel(xlabel, fontsize=11)
        ax.set_ylabel("Плотность", fontsize=11)
        ax.legend(fontsize=9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(alpha=0.25, linestyle="--")

    fig.suptitle(suptitle, fontsize=15, fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Сохранён: {filename}")


plot_overall(full_text, "eda_overall.png")
plot_by_group(by_genre,  LINE_COLORS[:3], "EDA — сравнение по жанрам",  "eda_by_genre.png")
plot_by_group(by_author, LINE_COLORS,     "EDA — сравнение по авторам", "eda_by_author.png")