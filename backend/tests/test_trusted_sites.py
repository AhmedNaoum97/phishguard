import pytest

from app.services.predictor import predict_phishing
from app.services.trusted_sites import is_trusted


@pytest.mark.parametrize("url", [
    "https://github.com", "https://www.google.com/search?q=weather", "dnb.no", "HTTPS://WWW.NAV.NO/arbeid",
])
def test_known_sites_are_trusted(url):
    assert is_trusted(url)
    assert predict_phishing(url)["is_phishing"] is False


@pytest.mark.parametrize("url", [
    "https://github.com.evil.tk/login",                # real site is evil.tk
    "https://github.com@evil.tk/login",                # everything before @ is ignored
    "https://evil.tk\\@github.com",                    # browsers read \ as /
    "https://sites.google.com/view/fake-bank",         # anyone can publish here
    "https://www.google.com/url?q=https://evil.tk",    # redirect to another site
    "https://www.google.com/url?q=https%3A%2F%2Fevil.tk",
    "https://dnb-no.com",
    "https://gіthub.com",                              # Cyrillic letter that looks like i
])
def test_lookalikes_and_tricks_are_not_trusted(url):
    assert not is_trusted(url)
