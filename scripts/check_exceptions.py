from src.exceptions import (
    LeadLensError,
    CrawlError,
    PageTimeoutError,
    BotBlockedError,
    PageNotFoundError,
    ExtractionError,
    EnrichmentError,
    ConfigurationError
)

from src.logger import get_logger


logger = get_logger("exception_test")

print("\n--- Exception Handling Check ---\n")


# Test 1: Specific exception

try:
    raise PageTimeoutError("Website loading timed out")

except PageTimeoutError as error:
    logger.warning(str(error))
    print("[PASS] Specific exception handled")


# Test 2: Parent exception

try:
    raise BotBlockedError("Website blocked automated access")

except CrawlError as error:
    logger.warning(str(error))
    print("[PASS] Parent exception handled")


# Test 3: Base application exception

try:
    raise ExtractionError("LLM extraction failed")

except LeadLensError as error:
    logger.warning(str(error))
    print("[PASS] Base exception handled")


# Test 4: Exception inheritance

assert issubclass(PageTimeoutError, CrawlError)
assert issubclass(BotBlockedError, CrawlError)
assert issubclass(PageNotFoundError, CrawlError)
assert issubclass(ExtractionError, LeadLensError)
assert issubclass(EnrichmentError, LeadLensError)
assert issubclass(ConfigurationError, LeadLensError)

print("[PASS] Exception hierarchy verified")


print("\n--- Exception Check Complete ---")