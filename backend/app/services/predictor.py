from pathlib import Path

import joblib

from ..features.extractor import extract_features, to_text
from .trusted_sites import is_trusted

_model_path = Path(__file__).parent.parent / "ml" / "phishguard_model_url_only.pkl"
_artifact = joblib.load(_model_path)  # loaded once, at import
_model = _artifact["model"]  # trained with classes 0 = legitimate, 1 = phishing
_threshold = _artifact["threshold"]  # chosen in retrain.py to limit false alarms


def predict_phishing(url: str, use_trusted_sites: bool = True) -> dict:
    """Check the trusted sites first, then let the model judge everything else."""
    if use_trusted_sites and is_trusted(url):
        return {
            "url": url,
            "is_phishing": False,
            "confidence": 1.0,
            "features": extract_features(url),
        }

    proba = float(_model.predict_proba([to_text(url)])[0][1])
    is_phishing = proba >= _threshold

    # Rescale so the threshold sits at 0.5: confidence then runs from 0.5 (unsure) to 1.0 (sure).
    if is_phishing:
        confidence = 0.5 + 0.5 * (proba - _threshold) / (1 - _threshold)
    else:
        confidence = 1 - 0.5 * proba / _threshold

    return {
        "url": url,
        "is_phishing": is_phishing,
        "confidence": confidence,
        "features": extract_features(url),  # shown to the user, not used by the model
    }
