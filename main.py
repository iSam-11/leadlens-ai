import argparse
import re

from urllib.parse import urlsplit
from src.logger import get_logger


logger = get_logger("leadlens")


def normalize_domain(value: str) -> str:

    value = value.strip().lower()

    if "://" not in value:
        value = "https://" + value

    parsed = urlsplit(value)

    domain = parsed.hostname

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS are supported")

    if not domain or not re.fullmatch(
        r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}",
        domain
    ):
        raise ValueError("Invalid domain")

    return domain


def parse_arguments():

    parser = argparse.ArgumentParser(
        description="LeadLens AI - Autonomous Lead Enrichment Agent"
    )

    parser.add_argument(
        "domains",
        nargs="+",
        help="Company domains to process"
    )

    parser.add_argument(
        "--output",
        default="output.json",
        help="Output JSON file path"
    )

    return parser.parse_args()


def main():

    args = parse_arguments()

    logger.info("LeadLens AI started")

    valid_domains = []

    for value in args.domains:

        try:
            domain = normalize_domain(value)

            if domain not in valid_domains:
                valid_domains.append(domain)

        except ValueError:
            logger.warning("Skipping invalid domain: %s", value)

    if not valid_domains:
        logger.error("No valid domains provided")
        return 1

    logger.info("Total unique domains: %s", len(valid_domains))

    for domain in valid_domains:
        logger.info("Domain queued: %s", domain)

    logger.info("Output file: %s", args.output)

    logger.info("LeadLens AI initialization completed")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())