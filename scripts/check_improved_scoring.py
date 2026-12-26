from src.prioritizer import score_url


TEST_CASES = {
    "/company/about-postman": 95,
    "/company/careers": 20,
    "/company/careers/open-positions": 10,
    "/company/leadership": 100,
    "/customers": 80,
    "/customers/chatbase": 55,
    "/customers/lovable": 55,
    "/contact-us": 90,
    "/platform": 70,
    "/features": 65,
    "/newsroom": 60,
    "/blog/company": 0,
    "/docs/products": 0,
    "/.well-known/security.txt": 0,
    "/use-cases": 75,
    "/pricing": 50
}


print("\n--- Improved Scoring Check ---\n")


for path, expected_score in TEST_CASES.items():

    url = f"https://example.com{path}"

    actual_score = score_url(url)

    assert actual_score == expected_score, (
        f"{path}: Expected {expected_score}, "
        f"received {actual_score}"
    )

    print(
        f"[PASS] {actual_score:3} | {path}"
    )


print("\nTotal tests passed:", len(TEST_CASES))

print("\n--- Improved Scoring Check Complete ---")