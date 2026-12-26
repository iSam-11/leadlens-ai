import argparse
import asyncio
import json
import re

from pathlib import Path
from urllib.parse import urlsplit

from src.pipeline import LeadLensPipeline
from src.logger import get_logger


logger = get_logger("leadlens")


def normalize_domain(value: str) -> str:

    value = value.strip().lower()

    if "://" not in value:

        value = f"https://{value}"

    parsed = urlsplit(value)

    if parsed.scheme not in ("http", "https"):

        raise ValueError("Unsupported URL protocol")

    if parsed.username or parsed.password:

        raise ValueError("URL credentials are not allowed")

    domain = parsed.hostname

    if not domain:

        raise ValueError("Invalid domain")

    pattern = (
        r"(?:[a-z0-9]"
        r"(?:[a-z0-9-]{0,61}[a-z0-9])?\.)+"
        r"[a-z]{2,63}"
    )

    if not re.fullmatch(pattern, domain):

        raise ValueError(f"Invalid domain: {domain}")

    return domain.removeprefix("www.")


def parse_arguments():

    parser = argparse.ArgumentParser(
        description=(
            "LeadLens AI - Autonomous Company "
            "Intelligence and Lead Enrichment Agent"
        )
    )

    parser.add_argument(
        "domains",
        nargs="+",
        help="Company domains to enrich"
    )

    parser.add_argument(
        "--output",
        default="output.json",
        help="Output JSON file path"
    )

    return parser.parse_args()


async def main():

    args = parse_arguments()

    logger.info("LeadLens AI started")

    domains = []

    seen_domains = set()

    for value in args.domains:

        try:

            domain = normalize_domain(value)

            if domain not in seen_domains:

                seen_domains.add(domain)

                domains.append(domain)

        except ValueError as error:

            logger.warning(
                "Skipping invalid input: %s | %s",
                value,
                error
            )

    if not domains:

        logger.error("No valid domains provided")

        return 1

    logger.info(
        "Total unique domains: %s",
        len(domains)
    )

    for domain in domains:

        logger.info("Domain queued: %s", domain)

    try:

        pipeline = LeadLensPipeline()

        report = await pipeline.run(domains)

        output_path = Path(args.output)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        temporary_path = output_path.with_suffix(
            output_path.suffix + ".tmp"
        )

        with temporary_path.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        temporary_path.replace(output_path)

        print("\n" + "=" * 60)

        print("LEADLENS AI - EXECUTION SUMMARY")

        print("=" * 60)

        print(
            "Total domains:",
            report["total_domains"]
        )

        print(
            "Successful domains:",
            report["successful_domains"]
        )

        print(
            "Failed domains:",
            report["failed_domains"]
        )

        print(
            "Execution time:",
            report["execution_seconds"],
            "seconds"
        )

        print(
            "Total LLM tokens:",
            report["llm_usage"]["total_tokens"]
        )

        print(
            "Tavily searches:",
            report["search_usage"]["total_searches"]
        )

        print(
            "Output file:",
            output_path.resolve()
        )

        print("=" * 60)

        return 0 if report["successful_domains"] else 1

    except Exception:

        logger.exception("Pipeline execution failed")

        return 1


if __name__ == "__main__":

    raise SystemExit(
        asyncio.run(main())
    )