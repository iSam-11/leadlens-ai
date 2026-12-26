from src.url_utils import canonicalize_url


print("\n--- URL Deduplication Check ---\n")


TEST_CASES = [
    (
        "https://www.example.com/about/",
        "https://example.com/about"
    ),

    (
        "https://example.com/about?utm_source=google",
        "https://example.com/about"
    ),

    (
        "https://example.com/about#team",
        "https://example.com/about"
    ),

    (
        "https://example.com/about?utm_campaign=test&utm_source=google",
        "https://example.com/about"
    ),

    (
        "https://EXAMPLE.COM/about",
        "https://example.com/about"
    ),

    (
        "https://example.com:443/about",
        "https://example.com/about"
    ),

    (
        "http://example.com:80/about",
        "http://example.com/about"
    ),

    (
        "https://example.com/",
        "https://example.com/"
    ),

    (
        "https://example.com/products/?ref=homepage",
        "https://example.com/products"
    )
]


for original, expected in TEST_CASES:

    actual = canonicalize_url(original)

    assert actual == expected, (
        f"Expected: {expected}\n"
        f"Actual: {actual}"
    )

    print("[PASS]", original)


print("\nTotal tests passed:", len(TEST_CASES))


# Test duplicate identification

urls = [
    "https://example.com/about",
    "https://www.example.com/about/",
    "https://example.com/about?utm_source=google",
    "https://example.com/contact"
]

unique_urls = {
    canonicalize_url(url)
    for url in urls
}

assert len(unique_urls) == 2

print("[PASS] Duplicate URLs identified")

print("\nUnique URLs:")

for url in sorted(unique_urls):
    print(url)


print("\n--- URL Deduplication Check Complete ---")