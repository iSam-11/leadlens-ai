import re

from urllib.parse import urlsplit, unquote

from src.logger import get_logger


logger = get_logger("prioritizer")


KEYWORD_SCORES = {
    "leadership": 100,
    "executives": 100,
    "management": 95,
    "about": 95,
    "team": 95,
    "founder": 95,
    "founders": 95,
    "contact": 90,
    "company": 85,
    "customers": 80,
    "customer": 80,
    "solutions": 75,
    "industries": 75,
    "use-cases": 75,
    "products": 70,
    "product": 70,
    "enterprise": 70,
    "platform": 70,
    "services": 65,
    "features": 65,
    "press": 60,
    "media": 60,
    "newsroom": 60,
    "sales": 55,
    "pricing": 50,
    "partners": 45,
    "careers": 20
}

LOW_PRIORITY_SCORES = {
    "careers": 20,
    "career": 20,
    "jobs": 10,
    "positions": 10,
    "openings": 10,
    "hiring": 10,
    "recruitment": 10
}

EXCLUDED_SEGMENTS = {
    "blog",
    "docs",
    "documentation",
    "changelog",
    "privacy",
    "terms",
    "login",
    "signup",
    "register",
    "legal",
    "status",
    "download",
    "security",
    "cookie",
    "cookies",
    "aup",
    "well-known"
}

def score_url(url: str) -> int:

    path = unquote(urlsplit(url).path).lower()

    segments = [
        segment
        for segment in path.split("/")
        if segment
    ]

    if not segments:
        return 0

    tokens = set(
        re.findall(r"[a-z0-9]+", path)
    )
    
    # Rule 1: Exclude irrelevant categories

    if (
        tokens.intersection(EXCLUDED_SEGMENTS)
        or set(segments).intersection(EXCLUDED_SEGMENTS)
    ):
        return 0

    # Rule 2: Override low-priority categories

    low_priority_scores = [
        score
        for keyword, score in LOW_PRIORITY_SCORES.items()
        if keyword in tokens
    ]

    if low_priority_scores:
        return min(low_priority_scores)

    # Rule 3: Reduce customer story priority

    if "customers" in segments:

        customer_index = segments.index("customers")

        if customer_index < len(segments) - 1:
            return 55

    # Rule 4: Calculate normal relevance score

    scores = [
        score
        for keyword, score in KEYWORD_SCORES.items()
        if keyword in tokens or keyword in segments
    ]

    return max(scores, default=0)

def get_page_category(url: str) -> str:

    path = unquote(
        urlsplit(url).path
    ).lower()

    segments = [
        segment
        for segment in path.split("/")
        if segment
    ]

    if not segments:
        return "homepage"

    tokens = set(
        re.findall(r"[a-z0-9]+", path)
    )

    if tokens.intersection({"leadership", "executives", "founders", "founder", "management"}):
        return "leadership"

    if tokens.intersection({"contact", "sales"}):
        return "contact"

    if tokens.intersection({"customers", "customer", "case", "stories"}):
        return "customers"

    if tokens.intersection({"careers", "career", "jobs", "positions", "hiring"}):
        return "careers"

    if tokens.intersection({"products", "product", "platform", "features"}):
        return "products"

    if tokens.intersection({"solutions", "industries", "use-cases"}):
        return "solutions"

    if tokens.intersection({"press", "media", "newsroom"}):
        return "press"

    if tokens.intersection({"about", "company", "team"}):
        return "company"

    return "other"

def prioritize_links(
    links: list[str],
    min_score: int = 1
) -> list[tuple[str, int]]:

    scored_links = []

    for url in set(links):

        score = score_url(url)

        if score >= min_score:

            scored_links.append((url, score))

    scored_links.sort(
        key=lambda item: (-item[1], item[0])
    )

    logger.info(
        "Prioritized %s relevant links",
        len(scored_links)
    )

    return scored_links