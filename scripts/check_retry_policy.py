import asyncio

from src.retry_policy import crawl_retry

from src.exceptions import (
    PageTimeoutError,
    PageNotFoundError,
    BotBlockedError,
    RateLimitError
)


async def test_retry_policy():

    print("\n--- Retry Policy Check ---\n")

    # Test 1: Temporary failure followed by success

    attempts = 0

    @crawl_retry
    async def temporary_failure():

        nonlocal attempts

        attempts += 1

        print(f"Attempt: {attempts}")

        if attempts < 3:

            raise PageTimeoutError(
                "Simulated timeout"
            )

        return "Success"

    result = await temporary_failure()

    assert result == "Success"
    assert attempts == 3

    print("[PASS] Temporary failure recovered")


    # Test 2: Permanent timeout

    attempts = 0

    @crawl_retry
    async def permanent_timeout():

        nonlocal attempts

        attempts += 1

        raise PageTimeoutError(
            "Simulated permanent timeout"
        )

    try:

        await permanent_timeout()

    except PageTimeoutError:

        assert attempts == 3

        print("[PASS] Retry limit respected")

    else:

        raise AssertionError(
            "Expected timeout was not raised"
        )


    # Test 3: Non-retryable failures

    for error_type in (
        PageNotFoundError,
        BotBlockedError,
        RateLimitError
    ):

        attempts = 0

        @crawl_retry
        async def non_retryable_failure():

            nonlocal attempts

            attempts += 1

            raise error_type(
                "Simulated non-retryable failure"
            )

        try:

            await non_retryable_failure()

        except error_type:

            assert attempts == 1

            print(
                f"[PASS] {error_type.__name__} "
                "not retried"
            )

        else:

            raise AssertionError(
                "Expected exception was not raised"
            )

    print("\n--- Retry Policy Check Complete ---")


if __name__ == "__main__":

    asyncio.run(test_retry_policy())