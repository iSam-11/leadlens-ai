from src.failure_detector import (
    validate_http_status,
    validate_page_content
)

from src.exceptions import (
    PageNotFoundError,
    BotBlockedError,
    RateLimitError,
    ServerError,
    EmptyContentError
)


def expect_error(function, expected_error, *args):

    try:
        function(*args)

    except expected_error:
        print(f"[PASS] {expected_error.__name__} detected")

    else:
        raise AssertionError(
            f"{expected_error.__name__} was not raised"
        )


print("\n--- Failure Detection Check ---\n")


# Test 1: Valid response

validate_http_status(200)

print("[PASS] Valid HTTP response accepted")


# Test 2: HTTP errors

expect_error(
    validate_http_status,
    PageNotFoundError,
    404
)

expect_error(
    validate_http_status,
    BotBlockedError,
    403
)

expect_error(
    validate_http_status,
    RateLimitError,
    429
)

expect_error(
    validate_http_status,
    ServerError,
    503
)


# Test 3: Challenge page

expect_error(
    validate_page_content,
    BotBlockedError,
    "Just a moment...",
    "Checking your browser"
)


# Test 4: Empty page

expect_error(
    validate_page_content,
    EmptyContentError,
    "Example Company",
    "   "
)


# Test 5: Valid content

validate_page_content(
    "Example Company",
    "We provide software solutions for businesses."
)

print("[PASS] Valid page content accepted")


print("\n--- Failure Detection Check Complete ---")