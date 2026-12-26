from src.preprocessor import ContentPreprocessor
from src.config import settings


def main():

    print("\n--- Content Preprocessing Check ---\n")

    preprocessor = ContentPreprocessor()

    sample_html = """
    <html>
        <head>
            <title>Example Company</title>
            <script>console.log("unnecessary")</script>
            <style>body {color: red;}</style>
        </head>

        <body>

            <nav>Home Products Login</nav>

            <main>

                <h1>Example Company</h1>

                <p>
                    Example Company provides cloud database
                    solutions for software developers and
                    enterprise organizations.
                </p>

                <p>
                    Our platform helps businesses manage
                    applications and scale their operations.
                </p>

                <p>Contact: support@example.com</p>

            </main>

        </body>
    </html>
    """

    sample_page = {
        "final_url": "https://example.com/",
        "title": "Example Company",
        "html": sample_html,
        "visible_text": (
            "Example Company provides cloud database "
            "solutions for developers. "
            "Contact support@example.com"
        ),
        "priority_score": 1000
    }

    cleaned = preprocessor.clean_page(sample_page)

    assert cleaned["content"]

    print("[PASS] Content extracted")

    assert "console.log" not in cleaned["content"]

    print("[PASS] JavaScript removed")

    assert "support@example.com" in cleaned["emails"]

    print("[PASS] Email extracted")

    assert (
        cleaned["content_length"]
        <= settings.max_chars_per_page
    )

    print("[PASS] Page size limit enforced")

    duplicate_page = sample_page.copy()

    duplicate_page["final_url"] = (
        "https://example.com/about"
    )

    result = preprocessor.preprocess_pages([
        sample_page,
        duplicate_page
    ])

    assert result["duplicates_removed"] == 1

    print("[PASS] Duplicate content removed")

    assert (
        result["total_characters"]
        <= settings.max_total_content_chars
    )

    print("[PASS] Total content limit enforced")

    assert len(result["sources"]) == 1

    print("[PASS] Source URLs preserved")

    print("\nExtracted content:\n")

    print(result["combined_content"])

    print("\nEmails:", result["emails"])

    print("\n--- All Preprocessing Checks Passed ---")


if __name__ == "__main__":

    main()