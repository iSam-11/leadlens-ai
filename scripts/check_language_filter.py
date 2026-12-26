from src.discovery import (
    is_non_english_url,
    discover_internal_links
)


print("\n--- Language Filtering Check ---\n")


assert is_non_english_url(
    "https://example.com/jp/about"
)

assert is_non_english_url(
    "https://example.com/de/contact"
)

assert is_non_english_url(
    "https://example.com/pt-br/company"
)

print("[PASS] Non-English locale prefixes detected")


assert not is_non_english_url(
    "https://example.com/about"
)

assert not is_non_english_url(
    "https://example.com/en/about"
)

assert not is_non_english_url(
    "https://example.com/"
)

print("[PASS] Default and English URLs accepted")


html = """
<a href="/about">About</a>
<a href="/contact">Contact</a>
<a href="/jp/about">Japanese</a>
<a href="/fr/contact">French</a>
<a href="/en/team">English Team</a>
"""


links = discover_internal_links(
    html,
    "https://example.com"
)


assert len(links) == 3

assert "https://example.com/jp/about" not in links

assert "https://example.com/fr/contact" not in links


print("[PASS] Localized pages excluded from discovery")

print("\nAccepted links:")

for link in links:
    print(link)


print("\n--- Language Filtering Check Complete ---")