"""Compare URL shapes between safe and phishing URLs in the training data."""
import csv
import re
from collections import defaultdict

SCHEME = re.compile(r"^https?://", re.IGNORECASE)

FILES = [
    ("malicious_phish", "../data/malicious_phish.csv", "url", "type",
     {"benign": "safe", "phishing": "phishing"}),
    ("PhiUSIIL", "../data/PhiUSIIL_Phishing_URL_Dataset.csv", "URL", "label",
     {"1": "safe", "0": "phishing"}),
]

print(f"{'dataset':<18}{'class':<10}{'urls':>9}{'homepage':>10}{'www':>8}")
for name, path, url_column, label_column, labels in FILES:
    counts = defaultdict(lambda: [0, 0, 0])  # urls, homepages, www
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
        for row in csv.DictReader(f):
            label = labels.get(row[label_column])
            if label is None:
                continue  # defacement and malware are not used for training
            url = SCHEME.sub("", row[url_column].strip())
            counts[label][0] += 1
            counts[label][1] += not re.search(r"[/?#]", url.rstrip("/"))
            counts[label][2] += url.lower().startswith("www.")
    for label in ("safe", "phishing"):
        urls, home, www = counts[label]
        print(f"{name:<18}{label:<10}{urls:>9}{home / urls:>10.1%}{www / urls:>8.1%}")