import random
import collections
from pathlib import Path
import hashlib
import json

import razdel

K = 3

folder = Path("./archive-2")
idx = Path("./index.json")

chains = {}  # {k: chain}

if idx.is_file():
    d = json.loads(idx.read_text())
    for k_str, words in d['chains'].items():
        k_int = int(k_str)
        chains[k_int] = {tuple(key.split("|||")): v for key, v in words.items()}
    print("Загружен index.json")
else:
    text = ""
    for f in folder.rglob("*.txt"):
        print(f"Загружен: {f.name}")
        text += f.read_text(encoding="utf-8", errors="ignore") + "\n"

    tokens = [t.text for t in razdel.tokenize(text)]
    print(f"Всего токенов: {len(tokens)}")

    # Строим цепи для всех k от 1 до K
    for k in range(1, K + 1):
        chain = collections.defaultdict(list)
        for i in range(len(tokens) - k):
            context = tuple(tokens[i : i + k])
            chain[context].append(tokens[i + k])
        chains[k] = chain
        print(f"k={k}: {len(chain)} контекстов")

    m = hashlib.md5()
    m.update(text.lower().encode("utf-8"))

    d = {
        "hash": m.hexdigest(),
        "chains": {
            str(k): {"|||".join(key): v for key, v in chain.items()}
            for k, chain in chains.items()
        }
    }
    with open("index.json", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


# Генерация с backoff
def generate(chains, k, n=40, temperature=1.0, seed=None):
    chain = chains[k]
    if seed:
        seed = seed.lower()
        matching = [c for c in chain.keys() if seed in c]
        context = random.choice(matching) if matching else random.choice(list(chain.keys()))
    else:
        context = random.choice(list(chain.keys()))

    result = list(context)
    for _ in range(n - k):
        # Пробуем k → k-1 → ... → 1
        next_word = None
        for level in range(k, 0, -1):
            key = tuple(result[-level:])
            if key in chains[level]:
                candidates = chains[level][key]
                counter = collections.Counter(candidates)
                words   = list(counter.keys())
                counts  = list(counter.values())
                weights = [c ** (1.0 / temperature) for c in counts]
                total   = sum(weights)
                weights = [w / total for w in weights]
                next_word = random.choices(words, weights=weights, k=1)[0]
                break
        if next_word is None:
            next_word = random.choice(list(chain.keys()))[0]
        result.append(next_word)
    return " ".join(result)


print(generate(chains, n=20, k=K, temperature=1.5, seed="привет"))
print(generate(chains, n=20, k=K, temperature=1.5, seed="грусть"))