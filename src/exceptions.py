class LeadLensError(Exception):
    """Base exception for LeadLens AI."""
    pass


class CrawlError(LeadLensError):
    """Raised when website crawling fails."""
    pass


class PageTimeoutError(CrawlError):
    """Raised when a webpage takes too long to load."""
    pass


class BotBlockedError(CrawlError):
    """Raised when a website blocks automated access."""
    pass


class PageNotFoundError(CrawlError):
    """Raised when a webpage does not exist."""
    pass


class ExtractionError(LeadLensError):
    """Raised when LLM extraction fails."""
    pass


class EnrichmentError(LeadLensError):
    """Raised when external search enrichment fails."""
    pass


class ConfigurationError(LeadLensError):
    """Raised when application configuration is invalid."""
    pass

class EmptyContentError(CrawlError):
    """Raised when a webpage contains no usable text."""
    pass


class RateLimitError(CrawlError):
    """Raised when a website limits requests."""
    pass


class ServerError(CrawlError):
    """Raised when a website returns a server error."""
    pass

class UnsafeURLError(CrawlError):
    """Raised when a URL points to an unsafe destination."""
    pass


class RobotsDeniedError(CrawlError):
    """Raised when crawling is disallowed by robots.txt."""
    pass