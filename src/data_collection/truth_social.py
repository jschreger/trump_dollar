"""
Truth Social Data Collection Script

Data Source: CNN Truth Social Archive
URL: https://ix.cnn.io/data/truth-social/truth_archive.json
Coverage: 2022-present (Trump's second presidential term activity)
Format: JSON array of posts

This archive is maintained by CNN and contains Trump's Truth Social posts.
The data is publicly accessible and updated periodically.

Usage:
    python truth_social.py [--output PATH]

    Default output: /Users/jms2476/Dropbox/AI_coding/Trump/raw/truth_social.json
"""

import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import requests

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Data source configuration
CNN_TRUTH_ARCHIVE_URL = "https://ix.cnn.io/data/truth-social/truth_archive.json"
DEFAULT_OUTPUT_PATH = Path("/Users/jms2476/Dropbox/AI_coding/Trump/raw/truth_social.json")

# Request configuration
REQUEST_TIMEOUT = 60  # seconds
USER_AGENT = "Mozilla/5.0 (research project)"


def fetch_truth_social_archive(url: str = CNN_TRUTH_ARCHIVE_URL) -> list[dict[str, Any]]:
    """
    Fetch the Truth Social archive from CNN.

    Args:
        url: URL to fetch the JSON archive from

    Returns:
        List of post dictionaries

    Raises:
        requests.RequestException: If the request fails
        json.JSONDecodeError: If the response is not valid JSON
    """
    logger.info(f"Fetching Truth Social archive from: {url}")

    headers = {"User-Agent": USER_AGENT}
    response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()

    logger.info(f"Response status: {response.status_code}")
    logger.info(f"Content length: {len(response.content):,} bytes")
    logger.info(f"Content encoding: {response.encoding}")

    # Parse JSON
    data = response.json()

    if not isinstance(data, list):
        raise ValueError(f"Expected JSON array, got {type(data).__name__}")

    logger.info(f"Parsed {len(data):,} posts from archive")
    return data


def validate_posts(posts: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Validate and analyze the post data structure.

    Args:
        posts: List of post dictionaries

    Returns:
        Dictionary with validation results and statistics
    """
    if not posts:
        return {"valid": False, "error": "Empty post list"}

    # Collect all unique fields across posts
    all_fields = set()
    for post in posts:
        all_fields.update(post.keys())

    # Analyze date range
    date_fields = ['created_at', 'date', 'timestamp', 'created', 'post_date']
    date_field = None
    dates = []

    for field in date_fields:
        if field in all_fields:
            date_field = field
            break

    if date_field:
        for post in posts:
            if date_field in post and post[date_field]:
                try:
                    # Try parsing various date formats
                    date_str = str(post[date_field])
                    for fmt in [
                        "%Y-%m-%dT%H:%M:%S.%fZ",
                        "%Y-%m-%dT%H:%M:%SZ",
                        "%Y-%m-%dT%H:%M:%S",
                        "%Y-%m-%d %H:%M:%S",
                        "%Y-%m-%d"
                    ]:
                        try:
                            dates.append(datetime.strptime(date_str[:26], fmt))
                            break
                        except ValueError:
                            continue
                except Exception:
                    pass

    # Sample post for structure analysis
    sample_post = posts[0] if posts else {}

    return {
        "valid": True,
        "post_count": len(posts),
        "fields": sorted(list(all_fields)),
        "date_field": date_field,
        "date_range": {
            "earliest": min(dates).isoformat() if dates else None,
            "latest": max(dates).isoformat() if dates else None,
            "parsed_count": len(dates)
        },
        "sample_post": sample_post
    }


def save_json(data: list[dict[str, Any]], output_path: Path) -> None:
    """
    Save data to JSON file.

    Args:
        data: Data to save
        output_path: Path to output file
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    file_size = output_path.stat().st_size
    logger.info(f"Saved {len(data):,} posts to {output_path}")
    logger.info(f"File size: {file_size:,} bytes ({file_size / 1024 / 1024:.2f} MB)")


def print_stats(validation: dict[str, Any]) -> None:
    """Print statistics about the collected data."""
    print("\n" + "=" * 60)
    print("TRUTH SOCIAL ARCHIVE STATISTICS")
    print("=" * 60)

    print(f"\nTotal Posts: {validation['post_count']:,}")

    if validation['date_range']['earliest']:
        print(f"\nDate Range:")
        print(f"  Earliest: {validation['date_range']['earliest']}")
        print(f"  Latest:   {validation['date_range']['latest']}")
        print(f"  Posts with valid dates: {validation['date_range']['parsed_count']:,}")

    print(f"\nAvailable Fields ({len(validation['fields'])}):")
    for field in validation['fields']:
        print(f"  - {field}")

    print(f"\nSample Post Structure:")
    sample = validation['sample_post']
    for key, value in sample.items():
        val_preview = str(value)[:80] + "..." if len(str(value)) > 80 else str(value)
        print(f"  {key}: {val_preview}")

    print("\n" + "=" * 60)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Fetch Trump's Truth Social posts from CNN archive"
    )
    parser.add_argument(
        "--output", "-o",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help=f"Output file path (default: {DEFAULT_OUTPUT_PATH})"
    )
    parser.add_argument(
        "--stats-only",
        action="store_true",
        help="Only print stats, don't save file"
    )
    args = parser.parse_args()

    try:
        # Fetch data
        posts = fetch_truth_social_archive()

        # Validate and analyze
        validation = validate_posts(posts)

        if not validation['valid']:
            logger.error(f"Validation failed: {validation.get('error')}")
            sys.exit(1)

        # Save unless stats-only mode
        if not args.stats_only:
            save_json(posts, args.output)

        # Print statistics
        print_stats(validation)

        return 0

    except requests.RequestException as e:
        logger.error(f"Request failed: {e}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        logger.error(f"JSON parsing failed: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise


if __name__ == "__main__":
    main()
