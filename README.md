# PhishGuard

A phishing URL detector with a React frontend, a FastAPI backend and a machine learning model, plus an honest record of how the model failed, why, and how it was fixed.

Paste a URL, and PhishGuard says whether it looks like phishing. It only reads the text of the URL and never visits the site.

## Results

Measured on URLs from sites the model has never seen:

| | Previous model | Current model |
| --- | --- | --- |
| False alarms | 54.2% | **5.1%** |
| Phishing caught | **79.8%** | 68.3% |
| Accuracy | 63.0% | **81.5%** |
| False alarms on 30 well-known sites (300 URLs) | 74% | **21%** |
| Model size | 19.6 MB | **1.7 MB** |

The current model misses more phishing in exchange for far fewer false alarms. That is deliberate: a tool that flags half of all safe sites gets ignored.

The first three rows use the same test URLs for both models, with the URL clean-up described below. The well-known sites row compares the original version with the current one.

## What went wrong, and the fix

The project went through three models. Each of the first two looked good on paper and failed on real URLs.

1. **Version 1 scored 100%** and then flagged every real URL with a path. All safe URLs in its training data were homepages, so it had learned "a path means phishing".
2. **Version 2 scored 89%** and still flagged 74% of URLs on well-known safe sites. The data showed why: 38.7% of phishing URLs started with `www`, but only 3.1% of safe ones did. The model had learned to distrust `www`.
3. **Version 3**, the current one:
   - removes `www`, `http(s)://` and the trailing slash, because they say nothing about safety
   - gives both classes the same number of homepages
   - reads the text of the URL (character n-grams and logistic regression) instead of measuring its shape
   - is tested only on sites that are not in the training data

**Lesson:** a high score only means something if the test data looks like the real world. Full write-up: [docs/model-investigation.md](docs/model-investigation.md).

## How it works

```
URL ──▶ Validate ──▶ Trusted site? ──yes──▶ Safe
                          │
                          no
                          ▼
                    Model scores the text ──▶ Phishing or Safe ──▶ Saved to history
```

- **Validation:** only `http` and `https` addresses with a real hostname are accepted.
- **Trusted sites:** phishers imitate big brands, so the model distrusts names like `github.com`. A short list of exact domains corrects that. Subdomains such as `sites.google.com` are not trusted, because anyone can publish there.
- **Threshold:** chosen on separate validation data to give about 5% false alarms.

## Tech stack

| Layer | Technology |
| --- | --- |
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI, Pydantic |
| Machine learning | scikit-learn (TF-IDF, logistic regression) |
| Database | SQLite, SQLAlchemy |
| Tests | pytest, 40 tests |

## Getting started

**Requirements:** Python 3.11 and Node.js 22.12+

**Backend**

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS/Linux
pip install -r requirements.txt
copy .env.example .env         # macOS/Linux: cp .env.example .env
python init_db.py
python -m uvicorn app.main:app --reload
```

**Frontend**, in a second terminal

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

**Checks**, from `backend`

```bash
python -m pytest            # all tests
python benchmark_fp.py      # false alarms on well-known sites, model only
```

To retrain, put `malicious_phish.csv` ([Kaggle](https://www.kaggle.com/datasets/sid321axn/malicious-urls-dataset)) and `PhiUSIIL_Phishing_URL_Dataset.csv` ([UCI](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset)) in `data/` and run `python retrain.py`.

## Known limitations

- **It misses about 1 in 3 phishing URLs.** Text alone is not enough. Real products also check domain age, reputation and page content.
- **Good lookalikes can pass.** The made-up domain `dnb-no.com` is rated safe.
- **A trusted site can still host a bad page.** The list speeds up the common case and is not a guarantee.
- **Test results assume equally many safe and phishing URLs.** In real traffic most URLs are safe, so a larger share of the alarms would be false.

This is a portfolio project, not a security product.

## AI assistance

I built this project with help from AI. The version 3 model, its training script and the benchmark were developed with Claude. I ran the training and tests on my own machine.

## License

MIT, see [LICENSE](LICENSE).
