#!/usr/bin/env python3
"""
Parse Factiva RTF export into structured CSV for validation.
"""

import re
import pandas as pd
from pathlib import Path
from striprtf.striprtf import rtf_to_text

DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump')
RAW_DIR = DATA_DIR / 'raw'


def parse_factiva_rtf(rtf_path: Path) -> list:
    """Parse Factiva RTF export into list of article records."""

    with open(rtf_path, 'r', encoding='utf-8', errors='ignore') as f:
        rtf_content = f.read()

    text = rtf_to_text(rtf_content)

    # Split by Document ID pattern
    # Each article ends with "Document XXXXX"
    articles = re.split(r'Document [A-Z0-9]+\s*', text)

    records = []

    for article in articles:
        if not article.strip():
            continue

        lines = article.strip().split('\n')
        if len(lines) < 2:
            continue

        # First line is usually the headline (with URL)
        headline_line = lines[0].strip()
        # Remove URL portion
        headline = re.sub(r'\("https?://[^"]+"\)', '', headline_line).strip()

        # Second line usually has source, date, word count
        meta_line = lines[1] if len(lines) > 1 else ''

        # Parse metadata
        source_match = re.search(r'(The Wall Street Journal|Financial Times|The New York Times)', meta_line)
        source = source_match.group(1) if source_match else 'Unknown'

        date_match = re.search(r'(\d{1,2}\s+\w+\s+\d{4})', meta_line)
        date = date_match.group(1) if date_match else ''

        # Rest is the article text
        article_text = ' '.join(lines[2:]) if len(lines) > 2 else ''

        # Check if it mentions Trump tweet/post and market movement
        trump_keywords = ['trump', 'president', 'truth social', 'tweet', 'post']
        market_keywords = ['fell', 'drop', 'plunge', 'tumble', 'decline', 'slump', 'tank', 'slide', 'sell-off', 'selloff']

        text_lower = (headline + ' ' + article_text).lower()
        has_trump = any(k in text_lower for k in trump_keywords)
        has_market_fall = any(k in text_lower for k in market_keywords)

        # Extract any percentage mentioned
        pct_match = re.search(r'(\d+\.?\d*)\s*(%|percent)', article_text, re.IGNORECASE)
        market_impact = f"-{pct_match.group(1)}%" if pct_match else ''

        records.append({
            'date': date,
            'headline': headline[:200],
            'source': source,
            'article_excerpt': article_text[:300],
            'market_impact': market_impact,
            'mentions_trump': has_trump,
            'mentions_market_fall': has_market_fall,
            'relevant': has_trump and has_market_fall
        })

    return records


def main():
    rtf_path = RAW_DIR / 'Factiva-20260201-1550.rtf'

    print(f"Parsing {rtf_path}...")
    records = parse_factiva_rtf(rtf_path)

    df = pd.DataFrame(records)

    print(f"\nTotal articles: {len(df)}")
    print(f"Mentions Trump: {df['mentions_trump'].sum()}")
    print(f"Mentions market fall: {df['mentions_market_fall'].sum()}")
    print(f"Both (relevant): {df['relevant'].sum()}")

    # Filter to relevant only
    relevant_df = df[df['relevant']].copy()

    print(f"\n=== RELEVANT ARTICLES ({len(relevant_df)}) ===")
    for _, row in relevant_df.iterrows():
        print(f"\n[{row['date']}] {row['source']}")
        print(f"  {row['headline']}")
        print(f"  Impact: {row['market_impact']}")

    # Save all articles
    output_path = RAW_DIR / 'factiva_parsed.csv'
    df.to_csv(output_path, index=False)
    print(f"\nSaved all articles to: {output_path}")

    # Save relevant articles
    relevant_path = RAW_DIR / 'news_validated_events.csv'
    relevant_df.to_csv(relevant_path, index=False)
    print(f"Saved relevant articles to: {relevant_path}")

    return df


if __name__ == '__main__':
    main()
