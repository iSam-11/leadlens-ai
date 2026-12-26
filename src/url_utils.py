from urllib.parse import (
    urlsplit,
    urlunsplit,
    unquote
)


TRACKING_PARAMETERS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "gclid",
    "fbclid",
    "ref"
}


def canonicalize_url(url: str) -> str:

    parsed = urlsplit(url.strip())

    scheme = parsed.scheme.lower()

    hostname = (parsed.hostname or "").lower()

    if hostname.startswith("www."):
        hostname = hostname[4:]

    port = parsed.port

    if port and not (
        (scheme == "https" and port == 443)
        or (scheme == "http" and port == 80)
    ):
        netloc = f"{hostname}:{port}"
    else:
        netloc = hostname

    path = unquote(parsed.path)

    if path != "/":
        path = path.rstrip("/")

    if not path:
        path = "/"

    query_parameters = []

    for parameter in parsed.query.split("&"):

        if not parameter:
            continue

        key = parameter.split("=", 1)[0].lower()

        if key in TRACKING_PARAMETERS:
            continue

        query_parameters.append(parameter)

    query = "&".join(sorted(query_parameters))

    return urlunsplit((
        scheme,
        netloc,
        path,
        query,
        ""
    ))