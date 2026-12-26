import re
import hashlib

import trafilatura

from bs4 import BeautifulSoup

from src.config import settings
from src.logger import get_logger


logger = get_logger("preprocessor")


class ContentPreprocessor:

    def normalize_text(self, text: str) -> str:

        lines = text.splitlines()

        cleaned_lines = []

        for line in lines:

            line = re.sub(r"\s+", " ", line).strip()

            if line:
                cleaned_lines.append(line)

        return "\n".join(cleaned_lines)


    def extract_with_trafilatura(self, html: str) -> str:

        if not html:
            return ""

        try:

            extracted = trafilatura.extract(
                html,
                include_comments=False,
                include_tables=True,
                favor_recall=True
            )

            return extracted or ""

        except Exception as error:

            logger.warning(
                "Trafilatura extraction failed: %s",
                error
            )

            return ""


    def extract_with_beautifulsoup(self, html: str) -> str:

        if not html:
            return ""

        soup = BeautifulSoup(html, "html.parser")

        for element in soup([
            "script",
            "style",
            "noscript",
            "svg",
            "iframe",
            "nav"
        ]):
            element.decompose()

        return soup.get_text(
            separator="\n",
            strip=True
        )


    def clean_page(self, page: dict) -> dict:

        html = page.get("html", "")

        visible_text = page.get("visible_text", "")

        text = self.extract_with_trafilatura(html)

        extraction_method = "trafilatura"

        if len(text.strip()) < settings.min_content_chars:

            text = self.extract_with_beautifulsoup(html)

            extraction_method = "beautifulsoup"

        if len(text.strip()) < settings.min_content_chars:

            text = visible_text

            extraction_method = "visible_text"

        text = self.normalize_text(text)

        # Preserve email addresses that extraction may omit.

        email_pattern = (
            r"[A-Za-z0-9._%+-]+@"
            r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
        )

        emails = sorted(set(
            re.findall(email_pattern, visible_text)
        ))

        original_length = len(text)

        text = text[:settings.max_chars_per_page]

        return {
            "url": page.get(
                "final_url",
                page.get("requested_url", "")
            ),
            "title": page.get("title", ""),
            "content": text,
            "emails": emails,
            "content_length": len(text),
            "original_length": original_length,
            "extraction_method": extraction_method,
            "priority_score": page.get(
                "priority_score",
                0
            )
        }


    def preprocess_pages(self, pages: list[dict]) -> dict:

        cleaned_pages = []

        seen_hashes = set()

        all_emails = set()

        content_blocks = []

        total_chars = 0

        duplicates_removed = 0

        sorted_pages = sorted(
            pages,
            key=lambda page: page.get(
                "priority_score",
                0
            ),
            reverse=True
        )

        for page in sorted_pages:

            cleaned = self.clean_page(page)

            text = cleaned["content"]

            all_emails.update(cleaned["emails"])

            if not text:
                continue

            content_hash = hashlib.sha256(
                text.encode("utf-8")
            ).hexdigest()

            if content_hash in seen_hashes:

                duplicates_removed += 1

                continue

            seen_hashes.add(content_hash)

            header = (
                f"\nSOURCE: {cleaned['url']}\n"
                f"TITLE: {cleaned['title']}\n"
                "CONTENT:\n"
            )

            remaining = (
                settings.max_total_content_chars
                - total_chars
            )

            if remaining <= len(header):
                continue

            text = text[:remaining - len(header)]

            block = header + text

            cleaned["content"] = text

            cleaned["content_length"] = len(text)

            cleaned_pages.append(cleaned)

            content_blocks.append(block)

            total_chars += len(block)

        combined_content = "".join(content_blocks)

        logger.info(
            "Preprocessing complete | Pages: %s | "
            "Characters: %s | Duplicates: %s | Emails: %s",
            len(cleaned_pages),
            len(combined_content),
            duplicates_removed,
            len(all_emails)
        )

        return {
            "pages": cleaned_pages,
            "combined_content": combined_content,
            "total_characters": len(combined_content),
            "duplicates_removed": duplicates_removed,
            "emails": sorted(all_emails),
            "sources": [
                page["url"]
                for page in cleaned_pages
            ]
        }