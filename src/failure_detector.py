from src.exceptions import (
    CrawlError,
    PageNotFoundError,
    BotBlockedError,
    EmptyContentError,
    RateLimitError,
    ServerError
)


BLOCKED_TITLES = (
    "access denied",
    "just a moment",
    "attention required",
    "request blocked",
    "verify you are human"
)


BLOCKED_CONTENT = (
    "verify that you are human",
    "checking your browser before accessing",
    "please complete the security check",
    "enable javascript and cookies to continue",
    "your request has been blocked"
)


def validate_http_status(status_code: int):

    if status_code == 404:
        raise PageNotFoundError("HTTP 404: Page not found")

    if status_code == 403:
        raise BotBlockedError("HTTP 403: Access forbidden")

    if status_code == 429:
        raise RateLimitError("HTTP 429: Too many requests")

    if 500 <= status_code <= 599:
        raise ServerError(
            f"HTTP {status_code}: Server error"
        )

    if status_code >= 400:
        raise CrawlError(
            f"HTTP {status_code}: Request failed"
        )


def validate_page_content(
    title: str,
    visible_text: str
):

    normalized_title = title.lower().strip()

    normalized_text = " ".join(
        visible_text.lower().split()
    )

    if any(
        phrase in normalized_title
        for phrase in BLOCKED_TITLES
    ):
        raise BotBlockedError(
            "Possible browser challenge detected in title"
        )

    if len(normalized_text) < 2000:

        if any(
            phrase in normalized_text
            for phrase in BLOCKED_CONTENT
        ):
            raise BotBlockedError(
                "Possible security challenge detected"
            )

    if not normalized_text:
        raise EmptyContentError(
            "Page contains no visible text"
        )