import asyncio
import ipaddress
import socket

from urllib.parse import urlsplit

from src.exceptions import UnsafeURLError
from src.logger import get_logger


logger = get_logger("url_safety")


ALLOWED_SCHEMES = {"http", "https"}

ALLOWED_PORTS = {80, 443}


def validate_url_structure(url: str) -> str:

    try:

        parsed = urlsplit(url)

        if parsed.scheme not in ALLOWED_SCHEMES:
            raise UnsafeURLError(
                "Unsupported URL protocol"
            )

        hostname = parsed.hostname

        if not hostname:
            raise UnsafeURLError(
                "Missing hostname"
            )

        if parsed.username or parsed.password:
            raise UnsafeURLError(
                "URL credentials are not allowed"
            )

        if parsed.port and parsed.port not in ALLOWED_PORTS:
            raise UnsafeURLError(
                "Non-standard port is not allowed"
            )

        hostname = hostname.lower().rstrip(".")

        if (
            hostname == "localhost"
            or hostname.endswith(".localhost")
            or hostname.endswith(".local")
        ):
            raise UnsafeURLError(
                "Local hostname is not allowed"
            )

        return hostname

    except ValueError as error:

        raise UnsafeURLError(
            "Malformed URL"
        ) from error


def validate_ip_address(address: str):

    try:

        ip = ipaddress.ip_address(address)

    except ValueError as error:

        raise UnsafeURLError(
            "Invalid IP address"
        ) from error

    if not ip.is_global or ip.is_multicast:

        raise UnsafeURLError(
            "Non-public IP address is not allowed"
        )


async def validate_public_url(url: str):

    hostname = validate_url_structure(url)

    try:

        addresses = await asyncio.wait_for(
            asyncio.to_thread(
                socket.getaddrinfo,
                hostname,
                None,
                type=socket.SOCK_STREAM
            ),
            timeout=5
        )

    except (OSError, TimeoutError) as error:

        raise UnsafeURLError(
            f"Unable to resolve hostname: {hostname}"
        ) from error

    if not addresses:

        raise UnsafeURLError(
            "No IP addresses found"
        )

    for address in addresses:

        ip = address[4][0]

        validate_ip_address(ip)

    logger.debug(
        "Public URL validation passed: %s",
        hostname
    )