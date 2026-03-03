# Python Backlink Extractor

A production-ready command-line backlink extractor written in Python.

## Features

- Command-line interface powered by `argparse`
- Request timeout handling
- Custom `User-Agent` header support
- Filters and extracts only `http` and `https` links
- Optional export to `.txt` or `.csv`
- End-of-run summary report

## Project Structure

- `backlink_extractor.py`
- `requirements.txt`
- `README.md`

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python backlink_extractor.py <url> [options]
```

### Options

- `-t, --timeout` Request timeout in seconds (default: `10`)
- `-u, --user-agent` Custom user-agent string
- `-o, --output` Output file path
- `-f, --format` Output format: `txt` or `csv`

## Examples

Extract links and print to terminal:

```bash
python backlink_extractor.py https://example.com
```

Save output as TXT:

```bash
python backlink_extractor.py https://example.com -o backlinks.txt -f txt
```

Save output as CSV:

```bash
python backlink_extractor.py https://example.com -o backlinks.csv -f csv
```

Use a custom user-agent and timeout:

```bash
python backlink_extractor.py https://example.com --timeout 5 --user-agent "MyCrawler/2.0"
```

## Notes

- If `--output` is provided without `--format`, the tool infers format from file extension (`.txt` or `.csv`).
- Relative links are automatically converted to absolute URLs.
- Duplicate links are removed before output.
