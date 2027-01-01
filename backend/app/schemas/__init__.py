import re
from datetime import datetime
from urllib.parse import urlparse

from pydantic import BaseModel, ConfigDict, Field, field_validator

from ..features.extractor import normalize_url

_SCHEME = re.compile(r"^([a-zA-Z][a-zA-Z0-9+.-]*)://")
_HOSTNAME = re.compile(r"^[\w-]+(\.[\w-]+)+$")


class ScanRequest(BaseModel):
    url: str = Field(max_length=2048)

    @field_validator("url")
    @classmethod
    def must_be_a_web_address(cls, value: str) -> str:
        value = value.strip()
        if not value or re.search(r"\s", value):
            raise ValueError("Enter one URL without spaces")
        scheme = _SCHEME.match(value)
        if scheme and scheme.group(1).lower() not in ("http", "https"):
            raise ValueError("Only http and https URLs are supported")
        try:
            hostname = urlparse(normalize_url(value)).hostname or ""
        except ValueError:
            hostname = ""
        if not _HOSTNAME.match(hostname):
            raise ValueError("Enter a valid URL, such as https://example.com")
        return value


class ScanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    url: str
    is_phishing: bool
    confidence: float
    scanned_at: datetime
