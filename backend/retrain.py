"""Train PhishGuard on URL text, tested only on domains it has never seen."""
import csv
import random
import re
from pathlib import Path
from urllib.parse import urlparse

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline

from app.features.extractor import normalize_url, to_text
from benchmark_fp import LEGIT_DOMAINS

DATA = Path("../data")
MODEL_PATH = Path("app/ml/phishguard_model_url_only.pkl")
SEED = 42
MAX_FALSE_ALARMS = 0.05  # accept at most 5% false alarms on the validation set


def read_urls(filename: str, url_column: str, label_column: str, wanted: str) -> set[str]:
    """Return unique, normalized URLs that have the wanted label."""
    urls = set()
    with open(DATA / filename, encoding="utf-8-sig", errors="replace", newline="") as f:
        for row in csv.DictReader(f):
            if row[label_column] != wanted:
                continue
            url = normalize_url(row[url_column])
            try:
                if urlparse(url).hostname:
                    urls.add(url)
            except ValueError:
                pass  # corrupted row, not a real URL
    return urls


def site(url: str) -> str:
    """Return the site a URL belongs to: login.example.com and example.com are one site."""
    parts = urlparse(url).hostname.split(".")
    two_part_suffix = len(parts) > 2 and len(parts[-2]) <= 3 and len(parts[-1]) == 2  # like .co.uk
    return ".".join(parts[-3:] if two_part_suffix else parts[-2:])


def is_homepage(url: str) -> bool:
    return not re.search(r"[/?#]", url.removeprefix("http://"))


safe = (read_urls("malicious_phish.csv", "url", "type", "benign")
        | read_urls("PhiUSIIL_Phishing_URL_Dataset.csv", "URL", "label", "1"))
phishing = (read_urls("malicious_phish.csv", "url", "type", "phishing")
            | read_urls("PhiUSIIL_Phishing_URL_Dataset.csv", "URL", "label", "0"))
conflicts = safe & phishing  # the same URL with both labels tells the model nothing
safe, phishing = sorted(safe - conflicts), sorted(phishing - conflicts)

# Give both classes the same number of homepages and the same number of deeper URLs.
rng = random.Random(SEED)
urls, labels = [], []
for homepage in (True, False):
    safe_part = [u for u in safe if is_homepage(u) is homepage]
    phish_part = [u for u in phishing if is_homepage(u) is homepage]
    n = min(len(safe_part), len(phish_part))
    urls += rng.sample(safe_part, n) + rng.sample(phish_part, n)
    labels += [0] * n + [1] * n

# Benchmark sites must stay unseen, or the benchmark would only test memory.
keep = [i for i, u in enumerate(urls) if site(u) not in LEGIT_DOMAINS]
texts = np.array([to_text(urls[i]) for i in keep], dtype=object)
y = np.array([labels[i] for i in keep])
sites = np.array([site(urls[i]) for i in keep])

# Split by site: 70% training, 10% validation, 20% test. No site is in two splits.
rest, test = next(GroupShuffleSplit(1, test_size=0.2, random_state=SEED).split(texts, y, sites))
a, b = next(GroupShuffleSplit(1, test_size=0.125, random_state=SEED).split(rest, y[rest], sites[rest]))
train, val = rest[a], rest[b]
print(f"URLs: {len(train)} training, {len(val)} validation, {len(test)} test")

model = make_pipeline(
    TfidfVectorizer(analyzer="char", ngram_range=(1, 4), min_df=5,
                    max_features=100_000, sublinear_tf=True, lowercase=False),
    LogisticRegression(C=4, max_iter=400, solver="liblinear"),
)
model.fit(texts[train], y[train])

# Pick the threshold on validation data, so the test result stays honest.
safe_scores = model.predict_proba(texts[val][y[val] == 0])[:, 1]
threshold = float(np.quantile(safe_scores, 1 - MAX_FALSE_ALARMS))

flagged = model.predict_proba(texts[test])[:, 1] >= threshold
is_phish = y[test] == 1
print(f"Threshold: {threshold:.2f}")
print("\nTest set (sites the model has never seen):")
print(f"  Phishing caught: {flagged[is_phish].mean():.1%}")
print(f"  False alarms:    {flagged[~is_phish].mean():.1%}")
print(f"  Precision:       {is_phish[flagged].mean():.1%}")
print(f"  Accuracy:        {(flagged == is_phish).mean():.1%}")

joblib.dump({"model": model, "threshold": threshold}, MODEL_PATH, compress=3)
print(f"\nSaved {MODEL_PATH} ({MODEL_PATH.stat().st_size / 1e6:.1f} MB)")
