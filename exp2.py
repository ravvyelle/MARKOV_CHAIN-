import random
import collections
import hashlib
import json
import re
from pathlib import Path

K = 2

folder = Path("./archive-2")
idx = Path("./indexexp2.json")

# токенизация через предложения
def sentence_tokenize(text: str) -> list[str]:

    text = re.sub(r"[\r\n\t]+", " ", text)
    text = re.sub(r" {2,}", " ", text)
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
    return sentences


if idx.is_file():
    print("Загружен indexexp2.json")
    d = json.loads(idx.read_text())
    chains = {}
    for k_str, words in d['chains'].items():
        k_int = int(k_str)
        chains[k_int] = {tuple(key.split("|||")): v for key, v in words.items()}
else:
    print("Читаем корпус")
    text = ""
    for f in folder.rglob("*.txt"):
        text += f.read_text(encoding="utf-8", errors="ignore") + "\n"

    tokens = sentence_tokenize(text)
    print(f"Всего предложений: {len(tokens)}")
    print(f"Уникальных:        {len(set(tokens))}")
    print(f"Пример токенов:")
    for t in tokens[:3]:
        print(f"  '{t}'")

    # Строим цепи для k=1..K
    chains = {}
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
        "hash":  m.hexdigest(),
        "level": "sentence",
        "chains": {
            str(k): {"|||".join(key): v for key, v in chain.items()}
            for k, chain in chains.items()
        }
    }
    with open("indexexp2.json", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    print("Сохранён: indexexp2.json")


def generate(chains, k, n=10, temperature=1.0, seed=None):
    chain = chains[k]

    if seed:
        seed = seed.lower()
        matching = [c for c in chain.keys() if seed in c[0].lower()]
        context = random.choice(matching) if matching else random.choice(list(chain.keys()))
    else:
        context = random.choice(list(chain.keys()))

    result = list(context)

    for _ in range(n - k):
        chosen = None
        for level in range(k, 0, -1):
            key_l = tuple(result[-level:])
            if key_l in chains[level]:
                cands = chains[level][key_l]
                cnt = collections.Counter(cands)
                words   = list(cnt.keys())
                counts  = list(cnt.values())
                weights = [c ** (1.0 / temperature) for c in counts]
                total   = sum(weights)
                weights = [w / total for w in weights]
                chosen = random.choices(words, weights=weights, k=1)[0]
                break
        if chosen is None:
            chosen = random.choice(list(chain.keys()))[0]
        result.append(chosen)

    return " ".join(result)

print("генерация через предолжения")


for k in range(1, K + 1):
    print(f"k={k}")
    print(generate(chains, k=k, n=5, temperature=1.0))

print(f"seed='любовь'")
print(generate(chains, k=1, n=5, temperature=1.0, seed="любовь"))