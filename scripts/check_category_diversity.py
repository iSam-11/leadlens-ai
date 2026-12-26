from src.prioritizer import get_page_category


print("\n--- Category Classification Check ---\n")


TEST_CASES = {
    "https://example.com/": "homepage",

    "https://example.com/leadership": "leadership",

    "https://example.com/contact-us": "contact",

    "https://example.com/customers": "customers",

    "https://example.com/customers/chatbase": "customers",

    "https://example.com/company/about": "company",

    "https://example.com/products": "products",

    "https://example.com/platform": "products",

    "https://example.com/solutions/healthcare": "solutions",

    "https://example.com/press": "press",

    "https://example.com/careers": "careers",

    "https://example.com/company/careers": "careers",

    "https://example.com/random-page": "other"
}


for url, expected in TEST_CASES.items():

    actual = get_page_category(url)

    assert actual == expected, (
        f"Expected {expected}, got {actual} for {url}"
    )

    print(f"[PASS] {expected:12} | {url}")


print("\nTotal tests passed:", len(TEST_CASES))

print("\n--- Category Classification Check Complete ---")