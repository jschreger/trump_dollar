"""
Twitter Archive Data Collection Script

Data Source: Complete Trump Tweets Archive by Mark Hershey
URL: https://github.com/MarkHershey/CompleteTrumpTweetsArchive
Coverage: 2009-2021 (entire Twitter history until account suspension)
Format: CSV files

This archive contains all of Trump's tweets from his @realDonaldTrump account,
split into two periods:
  - Before office: 2009-05-04 to 2017-01-19
  - In office: 2017-01-20 to 2021-01-08 (suspended on Jan 8, 2021)

The data is publicly accessible on GitHub.

Usage:
    python twitter_archive.py [--output PATH] [--stats-only]

    Default output: /Users/jms2476/Dropbox/AI_coding/Trump/raw/twitter_archive.csv
"""

import argparse
import csv
import logging
import ssl
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Data source configuration
GITHUB_BASE_URL = "https://raw.githubusercontent.com/MarkHershey/CompleteTrumpTweetsArchive/master/data"
CSV_FILES = {
    'before_office': f"{GITHUB_BASE_URL}/realDonaldTrump_bf_office.csv",
    'in_office': f"{GITHUB_BASE_URL}/realDonaldTrump_in_office.csv"
}
DEFAULT_OUTPUT_PATH = Path("/Users/jms2476/Dropbox/AI_coding/Trump/raw/twitter_archive.csv")

# Request configuration
REQUEST_TIMEOUT = 60  # seconds
USER_AGENT = "Mozilla/5.0 (research project)"


def create_ssl_context() -> ssl.SSLContext:
    """
    Create an SSL context for HTTPS requests.

    Note: This disables certificate verification for compatibility.
    In production, proper certificates should be used.
    """
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


def fetch_csv_file(url: str, ssl_context: ssl.SSLContext) -> str:
    """
    Fetch a CSV file from a URL.

    Args:
        url: URL to fetch
        ssl_context: SSL context to use

    Returns:
        CSV content as string

    Raises:
        urllib.error.URLError: If the request fails
    """
    logger.info(f"Fetching: {url}")
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    response = urllib.request.urlopen(req, context=ssl_context, timeout=REQUEST_TIMEOUT)
    content = response.read().decode('utf-8')
    logger.info(f"  Downloaded {len(content):,} bytes")
    return content


def download_twitter_archive(output_path: Path = DEFAULT_OUTPUT_PATH) -> list[dict[str, Any]]:
    """
    Download and combine the Twitter archive CSV files.

    Args:
        output_path: Path to save the combined CSV file

    Returns:
        List of tweet dictionaries

    Raises:
        urllib.error.URLError: If download fails
    """
    ssl_context = create_ssl_context()

    all_rows = []
    headers = None

    # Download files in order (before office, then in office)
    for period, url in [('before_office', CSV_FILES['before_office']),
                        ('in_office', CSV_FILES['in_office'])]:
        content = fetch_csv_file(url, ssl_context)

        # Parse CSV
        lines = content.strip().split('\n')
        reader = csv.reader(lines)

        for i, row in enumerate(reader):
            if i == 0:  # Header row
                if headers is None:
                    headers = row
                continue
            all_rows.append(row)

        logger.info(f"  Parsed {len(lines) - 1:,} tweets from {period} file")

    # Save combined file
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(all_rows)

    file_size = output_path.stat().st_size
    logger.info(f"Saved {len(all_rows):,} tweets to {output_path}")
    logger.info(f"File size: {file_size:,} bytes ({file_size / 1024 / 1024:.2f} MB)")

    # Convert to list of dicts for return
    tweets = []
    for row in all_rows:
        tweet = dict(zip(headers, row))
        tweets.append(tweet)

    return tweets


def load_existing_archive(path: Path = DEFAULT_OUTPUT_PATH) -> list[dict[str, Any]]:
    """
    Load an existing Twitter archive from disk.

    Args:
        path: Path to the CSV file

    Returns:
        List of tweet dictionaries
    """
    if not path.exists():
        raise FileNotFoundError(f"Archive not found: {path}")

    tweets = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            tweets.append(dict(row))

    return tweets


def analyze_tweets(tweets: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Analyze the tweet data and return statistics.

    Args:
        tweets: List of tweet dictionaries

    Returns:
        Dictionary with analysis results
    """
    if not tweets:
        return {"valid": False, "error": "Empty tweet list"}

    # Get column names
    columns = list(tweets[0].keys()) if tweets else []

    # Parse dates
    dates = []
    date_field = None

    # Look for time/date field (check with/without leading space)
    for field in ['Time', ' Time', 'time', ' time', 'date', 'created_at', 'timestamp']:
        if field in columns:
            date_field = field
            break

    if date_field:
        for tweet in tweets:
            date_str = tweet.get(date_field, '').strip()
            if date_str:
                # Try various date formats
                for fmt in [
                    "%Y-%m-%d %H:%M",
                    "%Y-%m-%d %H:%M:%S",
                    "%Y-%m-%dT%H:%M:%S",
                    "%Y-%m-%d"
                ]:
                    try:
                        dates.append(datetime.strptime(date_str, fmt))
                        break
                    except ValueError:
                        continue

    # Get sample tweet
    sample_tweet = tweets[0] if tweets else {}

    return {
        "valid": True,
        "tweet_count": len(tweets),
        "columns": columns,
        "date_field": date_field,
        "date_range": {
            "earliest": min(dates).strftime("%Y-%m-%d %H:%M") if dates else None,
            "latest": max(dates).strftime("%Y-%m-%d %H:%M") if dates else None,
            "parsed_count": len(dates)
        },
        "sample_tweet": sample_tweet
    }


def print_stats(analysis: dict[str, Any]) -> None:
    """Print statistics about the Twitter archive."""
    print("\n" + "=" * 60)
    print("TWITTER ARCHIVE STATISTICS")
    print("=" * 60)

    print(f"\nTotal Tweets: {analysis['tweet_count']:,}")

    if analysis['date_range']['earliest']:
        print(f"\nDate Range:")
        print(f"  Earliest: {analysis['date_range']['earliest']}")
        print(f"  Latest:   {analysis['date_range']['latest']}")
        print(f"  Tweets with valid dates: {analysis['date_range']['parsed_count']:,}")

    print(f"\nColumns ({len(analysis['columns'])}):")
    for col in analysis['columns']:
        print(f"  - {col}")

    print(f"\nSample Tweet:")
    for key, value in analysis['sample_tweet'].items():
        val_preview = str(value)[:80] + "..." if len(str(value)) > 80 else str(value)
        print(f"  {key}: {val_preview}")

    print("\n" + "=" * 60)
    print("Data Source: https://github.com/MarkHershey/CompleteTrumpTweetsArchive")
    print("=" * 60)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Fetch Trump's Twitter archive from GitHub"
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
        help="Only print stats from existing file, don't download"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force re-download even if file exists"
    )
    args = parser.parse_args()

    try:
        if args.stats_only:
            # Load existing file
            logger.info(f"Loading existing archive from {args.output}")
            tweets = load_existing_archive(args.output)
        elif args.output.exists() and not args.force:
            # Use existing file
            logger.info(f"Using existing archive at {args.output} (use --force to re-download)")
            tweets = load_existing_archive(args.output)
        else:
            # Download fresh data
            tweets = download_twitter_archive(args.output)

        # Analyze and print stats
        analysis = analyze_tweets(tweets)

        if not analysis['valid']:
            logger.error(f"Analysis failed: {analysis.get('error')}")
            sys.exit(1)

        print_stats(analysis)

        return 0

    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise


if __name__ == "__main__":
    main()
