"""Measure how often the PhishGuard model flags legitimate sites as phishing."""

LEGIT_DOMAINS = [
    "github.com", "google.com", "microsoft.com", "apple.com", "wikipedia.org",
    "bbc.com", "cnn.com", "stackoverflow.com", "python.org", "mozilla.org",
    "amazon.com", "netflix.com", "spotify.com", "reddit.com", "linkedin.com",
    "nav.no", "dnb.no", "vg.no", "finn.no", "skatteetaten.no",
    "posten.no", "nrk.no", "aftenposten.no", "politiet.no", "helsenorge.no",
    "oslo.kommune.no", "uio.no", "ntnu.no", "ruter.no", "vipps.no",
]
PATHS = ["", "/", "/about", "/en/help/contact", "/search?q=weather"]


def main() -> None:
    from app.services.predictor import predict_phishing

    def count_flagged(prefix: str, path: str) -> int:
        return sum(
            # The model is measured alone: these sites are on the trusted list, so using it would be cheating.
            predict_phishing(f"https://{prefix}{domain}{path}", use_trusted_sites=False)["is_phishing"]
            for domain in LEGIT_DOMAINS
        )

    total = 0
    print(f"{'path':<22}{'no www':>8}{'www':>8}")
    for path in PATHS:
        bare, www = count_flagged("", path), count_flagged("www.", path)
        total += bare + www
        print(f"{path or '(homepage)':<22}{bare:>5}/30{www:>5}/30")

    checked = len(LEGIT_DOMAINS) * len(PATHS) * 2
    print(f"\nFalse positives: {total}/{checked} ({total / checked:.0%})")


if __name__ == "__main__":
    main()
