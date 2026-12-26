import asyncio

from src.url_safety import (
    validate_url_structure,
    validate_ip_address,
    validate_public_url
)

from src.exceptions import UnsafeURLError


def expect_rejection(function, value):

    try:

        function(value)

    except UnsafeURLError:

        print(f"[PASS] Rejected: {value}")

    else:

        raise AssertionError(
            f"Unsafe value was accepted: {value}"
        )


async def test_url_safety():

    print("\n--- URL Safety Check ---\n")

    # Test 1: Valid URL structure

    assert validate_url_structure(
        "https://example.com"
    ) == "example.com"

    print("[PASS] Valid URL structure accepted")

    # Test 2: Unsafe URL structures

    unsafe_urls = [
        "file:///example.txt",
        "ftp://example.com",
        "http://localhost",
        "http://example.local",
        "https://user:password@example.com",
        "https://example.com:8080"
    ]

    for url in unsafe_urls:

        expect_rejection(
            validate_url_structure,
            url
        )

    # Test 3: Non-public IP addresses

    unsafe_ips = [
        "127.0.0.1",
        "10.0.0.1",
        "192.168.1.1",
        "172.16.0.1",
        "169.254.169.254",
        "0.0.0.0",
        "::1",
        "fc00::1"
    ]

    for ip in unsafe_ips:

        expect_rejection(
            validate_ip_address,
            ip
        )

    # Test 4: Public IP validation

    validate_ip_address("8.8.8.8")

    print("[PASS] Public IP accepted")

    # Test 5: Real public domain validation

    await validate_public_url(
        "https://supabase.com"
    )

    print("[PASS] Public domain validated")

    print("\n--- URL Safety Check Complete ---")


if __name__ == "__main__":

    asyncio.run(test_url_safety())