"""T-4109. In-memory CPU intake model. No storage, model server, live selection or project discovery."""
import math
import random
import re
import zlib
from collections import Counter

from sampo import capclass, jeffexport

DIM = 16384
TEMPERATURES = (0.35, 0.5, 0.7, 0.85, 1.0, 1.2, 1.5, 2.0, 3.0)
HEADS = ("type", "tier")


def words(text):
    """One normalized request for both heads. Exclude explicit answers and ticket numbers."""
    raw = jeffexport.untagged(text[:800])[:capclass.TEXT].casefold()
    return re.findall(r"[^\W\d_]+", raw)


def features(tokens):
    """A bounded sparse vector, with separate prefixes for word, adjacent pair and character features."""
    counts = Counter()
    prev = b""
    for word in tokens:
        data = word.encode()
        counts[zlib.crc32(b"w" + data) % DIM] += 3
        if prev:
            counts[zlib.crc32(b"p" + prev + b" " + data) % DIM] += 2
        prev = data
        padded = "^" + word + "$"
        for i in range(len(word)):
            counts[zlib.crc32(padded[i:i+3].encode(), 11) % DIM] += 1
    norm = math.sqrt(sum(v*v for v in counts.values()))
    return [(i, count / norm) for i, count in counts.items()] + [(DIM, 0.15)] if norm else []


def probabilities(logits, temp):
    high = max(logits)
    vals = [math.exp((v - high) / temp) for v in logits]
    total = sum(vals)
    return [v / total for v in vals]


def logits(head, vector):
    return [sum(w[i]*v for i, v in vector) for w in head["weights"]]


def train(fit, calibrate):
    """Rows contain (features, type, tier). Calibration selects a temperature by log loss on a disjoint set."""
    if len(fit) < 32 or len(calibrate) < 16:
        raise ValueError("insufficient training or calibration examples")
    heads = {}
    for index, name in enumerate(HEADS, 1):
        labels = sorted({r[index] for r in fit})
        if len(labels) < 2:
            continue
        heads[name] = dict(labels=labels, weights=[[0.]*(DIM+1) for _ in labels], temp=1.)
    rng = random.Random(4109)
    order = list(fit)
    for epoch in range(5):
        rng.shuffle(order)
        rate = 1.6 / math.sqrt(epoch+1)
        for row in order:
            vector = row[0]
            for index, name in enumerate(HEADS, 1):
                if name not in heads:
                    continue
                head = heads[name]
                scores = probabilities(logits(head, vector), 1.)
                for label, weight, prob in zip(head["labels"], head["weights"], scores):
                    step = rate * ((label == row[index]) - prob)
                    for i, v in vector:
                        weight[i] += step * v
    for index, name in enumerate(HEADS, 1):
        if name not in heads:
            continue
        head = heads[name]
        labels = head["labels"]
        examples = [(logits(head, row[0]), labels.index(row[index])) for row in calibrate if row[index] in labels]
        if len(examples) < 16:
            del heads[name]
            continue
        def loss(t):
            return -sum(math.log(max(1e-15, probabilities(s, t)[y])) for s, y in examples)
        head["temp"] = min(TEMPERATURES, key=loss)
    return heads


def predict(heads, text, bar=capclass.BAR):
    """Return scores for offline evaluation. Only choice is actionable, and it is None on abstention."""
    if not 0 <= bar <= 1:
        raise ValueError("invalid threshold")
    vector = features(words(text))
    if not vector:
        return {}
    out = {}
    for name, head in heads.items():
        scores = probabilities(logits(head, vector), head["temp"])
        prob = max(scores)
        label = head["labels"][scores.index(prob)]
        out[name] = dict(choice=label if prob >= bar else None, top=label, probability=prob)
    return out
