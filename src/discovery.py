from urllib.parse import urljoin, urlsplit, urlunsplit
from src.url_utils import canonicalize_url
from bs4 import BeautifulSoup

from src.logger import get_logger


logger = get_logger("discovery")


EXCLUDED_EXTENSIONS = (
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".svg",
    ".webp",
    ".pdf",
    ".zip",
    ".mp4",
    ".mp3",
    ".css",
    ".js",
    ".ico"
)
NON_ENGLISH_LOCALES = {
    "jp", "ja", "ja-jp",
    "de", "de-de",
    "fr", "fr-fr",
    "es", "es-es", "es-mx",
    "pt", "pt-br", "pt-pt",
    "zh", "zh-cn", "zh-tw",
    "ko", "ko-kr",
    "ru", "ru-ru",
    "it", "it-it",
    "ar", "hi",
    "nl", "tr", "vi",
    "th", "id", "pl"
}


def normalize_host(host: str) -> str:

    return host.lower().removeprefix("www.")
def is_non_english_url(url: str) -> bool:

    path = urlsplit(url).path.lower()

    segments = [
        segment
        for segment in path.split("/")
        if segment
    ]

    if not segments:
        return False

    return segments[0] in NON_ENGLISH_LOCALES

def discover_internal_links(
    html: str,
    base_url: str
) -> list[str]:

    soup = BeautifulSoup(html, "html.parser")

    base_host = normalize_host(
        urlsplit(base_url).hostname or ""
    )

    discovered_links = set()

    for anchor in soup.find_all("a", href=True):

        href = anchor["href"].strip()

        if not href or href.startswith("#"):
            continue

        try:

            absolute_url = urljoin(base_url, href)

            parsed = urlsplit(absolute_url)

            if parsed.scheme not in ("http", "https"):
                continue

            link_host = normalize_host(
                parsed.hostname or ""
            )

            if link_host != base_host:
                continue
            if is_non_english_url(absolute_url):
                logger.debug(
                     "Skipping localized page: %s",
                      absolute_url
                )
                continue


            if parsed.username or parsed.password:
                continue

            if parsed.path.lower().endswith(
                EXCLUDED_EXTENSIONS
            ):
                continue

            clean_url = canonicalize_url(absolute_url)
            discovered_links.add(clean_url)

        except ValueError:

            logger.debug("Skipping malformed link")

    links = sorted(discovered_links)

    logger.info(
        "Discovered %s unique internal links",
        len(links)
    )

    return links