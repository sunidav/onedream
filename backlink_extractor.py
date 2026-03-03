#!/usr/bin/env python3
"""Production-ready backlink extractor CLI tool."""

from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path
from typing import Iterable, List, Set
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from requests import Response
from requests.exceptions import RequestException, Timeout

DEFAULT_USER_AGENT = "BacklinkExtractor/1.0 (+https://example.com/backlink-extractor)"


def parse_arguments() -> argparse.Namespace:
    """Parse and validate command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Extract backlinks from a web page and optionally save them to a file."
    )
    parser.add_argument("url", help="Target URL to scan for backlinks.")
    parser.add_argument(
        "-t",
        "--timeout",
        type=float,
        default=10.0,
        help="Request timeout in seconds (default: 10).",
    )
    parser.add_argument(
        "-u",
        "--user-agent",
        default=DEFAULT_USER_AGENT,
        help="Custom User-Agent header for HTTP requests.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output file path. Required when --format is used.",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=("txt", "csv"),
        help="Output format for saved links (txt or csv).",
    )

    args = parser.parse_args()

    if args.timeout <= 0:
        parser.error("--timeout must be greater than 0.")

    if args.format and not args.output:
        parser.error("--output is required when --format is specified.")

    if args.output and not args.format:
        suffix = args.output.suffix.lower().lstrip(".")
        if suffix in {"txt", "csv"}:
            args.format = suffix
        else:
            parser.error("Provide --format when output extension is not .txt or .csv.")

    return args


def fetch_html(url: str, timeout: float, user_agent: str) -> Response:
    """Fetch HTML content from the target URL."""
    headers = {"User-Agent": user_agent}
    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()
    return response


def is_http_link(link: str) -> bool:
    """Check if URL scheme is HTTP/HTTPS."""
    parsed = urlparse(link)
    return parsed.scheme in {"http", "https"}


def extract_backlinks(html: str, base_url: str) -> List[str]:
    """Extract and normalize HTTP/HTTPS links from the HTML."""
    soup = BeautifulSoup(html, "html.parser")
    unique_links: Set[str] = set()

    for anchor in soup.find_all("a", href=True):
        href = anchor.get("href", "").strip()
        if not href:
            continue

        absolute_url = urljoin(base_url, href)
        if is_http_link(absolute_url):
            unique_links.add(absolute_url)

    return sorted(unique_links)


def save_links(links: Iterable[str], output_path: Path, output_format: str) -> None:
    """Save links to a text or CSV file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if output_format == "txt":
        output_path.write_text("\n".join(links), encoding="utf-8")
        return

    if output_format == "csv":
        with output_path.open("w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(["link"])
            for link in links:
                writer.writerow([link])
        return

    raise ValueError(f"Unsupported output format: {output_format}")


def print_summary(target_url: str, links: List[str], elapsed_seconds: float, output: Path | None) -> None:
    """Print a summary report after extraction."""
    print("\n--- Backlink Extraction Summary ---")
    print(f"Target URL        : {target_url}")
    print(f"Backlinks found   : {len(links)}")
    print(f"Elapsed time (s)  : {elapsed_seconds:.2f}")
    print(f"Output file       : {output if output else 'Not saved'}")


def main() -> int:
    """Entrypoint for CLI usage."""
    args = parse_arguments()
    start_time = time.perf_counter()

    try:
        response = fetch_html(args.url, args.timeout, args.user_agent)
    except Timeout:
        print(f"Error: Request timed out after {args.timeout} seconds.", file=sys.stderr)
        return 1
    except RequestException as exc:
        print(f"Error: Failed to fetch URL: {exc}", file=sys.stderr)
        return 1

    links = extract_backlinks(response.text, args.url)

    for link in links:
        print(link)

    if args.output and args.format:
        try:
            save_links(links, args.output, args.format)
        except OSError as exc:
            print(f"Error: Unable to write output file: {exc}", file=sys.stderr)
            return 1

    elapsed = time.perf_counter() - start_time
    print_summary(args.url, links, elapsed, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
