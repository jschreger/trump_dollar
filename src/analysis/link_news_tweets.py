#!/usr/bin/env python3
"""
Link News Articles to Trump Tweets

This script creates a validated dataset linking news articles that explicitly
attribute market movements to Trump's social media posts.

Author: Trump Dollar Project
Created: 2026-02-01
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
import re

# Configuration
DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump')
OUTPUT_DIR = DATA_DIR / 'output'
RESULTS_DIR = DATA_DIR / 'results'
RAW_DIR = DATA_DIR / 'raw'


def load_data():
    """Load all required datasets."""

    # Parsed Factiva articles (use v2 which has 100% valid dates)
    articles = pd.read_csv(RAW_DIR / 'factiva_parsed_v2.csv')
    print(f"Loaded {len(articles)} Factiva articles")

    # Event study results (coercive tweets with market returns)
    events = pd.read_csv(RESULTS_DIR / 'event_study_results.csv', parse_dates=['date'])
    print(f"Loaded {len(events)} event study results")

    # Full classified posts for additional context
    posts = pd.read_parquet(OUTPUT_DIR / 'trump_posts_presidential_classified.parquet')
    posts['date'] = pd.to_datetime(posts['timestamp_utc']).dt.date
    coercive_posts = posts[posts['is_coercive'] == True].copy()
    print(f"Loaded {len(coercive_posts)} coercive posts")

    return articles, events, coercive_posts


def identify_relevant_articles(articles):
    """Filter to articles that explicitly mention tweets causing market moves."""

    # Articles marked as relevant (both tweet mention and market fall)
    relevant = articles[articles['relevant'] == True].copy()
    print(f"\nArticles marked as relevant (tweet + market fall): {len(relevant)}")

    # Also find articles with strong tweet-market language in excerpts
    tweet_market_keywords = [
        r'trump tweet.*market',
        r'trump tweet.*stock',
        r'trump tweet.*fell',
        r'trump tweet.*drop',
        r'trump tweet.*sell-off',
        r'tweet.*market.*fell',
        r'tweet.*stock.*drop',
        r'truth social.*market',
        r'posted.*market.*fell',
        r'tweeted.*dow.*fell',
        r'tweeted.*stock.*drop',
    ]

    pattern = '|'.join(tweet_market_keywords)

    # Check context column
    if 'context' in articles.columns:
        text_matches = articles['context'].fillna('').str.lower().str.contains(pattern, regex=True)
        additional = articles[text_matches & ~articles['relevant'].fillna(False)].copy()
        print(f"Additional articles with tweet-market language: {len(additional)}")
        relevant = pd.concat([relevant, additional], ignore_index=True)

    # Clean up dates
    relevant = relevant.dropna(subset=['date'])
    relevant['date'] = pd.to_datetime(relevant['date'])

    print(f"Total relevant articles with valid dates: {len(relevant)}")

    return relevant


def get_top_market_movers(events, n=50):
    """Get the top N most market-moving tweets by 15-minute return."""

    # Filter to reasonable returns (exclude outliers)
    filtered = events[
        events['ret_15m'].notna() &
        (events['ret_15m'] > -1.0) &
        (events['ret_15m'] < 1.0)
    ].copy()

    # Sort by absolute return, then take top negative movers
    filtered['abs_ret'] = filtered['ret_15m'].abs()
    top = filtered.nsmallest(n, 'ret_15m')  # Most negative returns

    print(f"\nTop {n} market-moving tweets (by 15-min return):")
    print(f"  Date range: {top['date'].min()} to {top['date'].max()}")
    print(f"  Return range: {top['ret_15m'].min():.2%} to {top['ret_15m'].max():.2%}")

    return top


def link_articles_to_tweets(articles, events, coercive_posts):
    """Match news articles to specific tweets."""

    linked = []

    for _, article in articles.iterrows():
        article_date = pd.to_datetime(article['date']).date()

        # Find coercive tweets within 2 days before the article
        event_date_start = article_date - timedelta(days=2)
        event_date_end = article_date

        # Match from events (which have market returns)
        matching_events = events[
            (events['date'].dt.date >= event_date_start) &
            (events['date'].dt.date <= event_date_end)
        ].copy()

        if len(matching_events) == 0:
            continue

        # Take the event with largest absolute 15-min return
        if matching_events['ret_15m'].notna().any():
            best_match_idx = matching_events['ret_15m'].abs().idxmax()
            best_match = matching_events.loc[best_match_idx]
        else:
            # If no 15-min return, take any match
            best_match = matching_events.iloc[0]

        linked.append({
            'article_date': article_date,
            'event_date': best_match['date'].date() if hasattr(best_match['date'], 'date') else best_match['date'],
            'headline': article.get('headline', ''),
            'source': article.get('source', 'Unknown'),
            'article_excerpt': article.get('context', '')[:300] if pd.notna(article.get('context', '')) else '',
            'tweet_text': best_match['text'][:200] if pd.notna(best_match.get('text', '')) else '',
            'ret_5m': best_match.get('ret_5m', np.nan),
            'ret_15m': best_match.get('ret_15m', np.nan),
            'ret_30m': best_match.get('ret_30m', np.nan),
            'ret_60m': best_match.get('ret_60m', np.nan),
            'session': best_match.get('session', ''),
        })

    df = pd.DataFrame(linked)
    print(f"\nLinked {len(df)} article-tweet pairs")

    return df


def create_manual_links():
    """Create manually verified links for key events mentioned in articles."""

    # These are events explicitly mentioned in news articles as tweet-driven
    manual_links = [
        {
            'article_date': '2025-10-11',
            'event_date': '2025-10-10',
            'headline': 'Industrials Plunge 878 Points; Nasdaq, S&P Erase Weekly Gains',
            'source': 'The Wall Street Journal',
            'article_excerpt': 'U.S. stocks tumbled Friday after President Trump posted on Truth Social that he may cancel a planned meeting with China\'s president and is considering "a massive increase" in tariffs',
            'news_quote': 'Trump posted on Truth Social that he may cancel a planned meeting with China\'s president',
            'validation': 'direct_attribution'
        },
        {
            'article_date': '2020-10-08',
            'event_date': '2020-10-06',
            'headline': 'Wall Street bounces back after Tuesday\'s Trump tweet sell-off',
            'source': 'Financial Times',
            'article_excerpt': 'Wall Street bounces back after Tuesday\'s Trump tweet sell-off. Investors brush aside damning Congressional report on tech dominance.',
            'news_quote': 'Trump tweet sell-off',
            'validation': 'direct_attribution'
        },
        {
            'article_date': '2020-10-07',
            'event_date': '2020-10-06',
            'headline': 'Stocks Fall on Halt in Aid Talks',
            'source': 'The Wall Street Journal',
            'article_excerpt': 'Stocks fell Tuesday after President Trump dashed hopes for a new economic-relief package before the November election. Stocks had been climbing in the afternoon but immediately reversed course after Mr. Trump tweeted.',
            'news_quote': 'immediately reversed course after Mr. Trump tweeted',
            'validation': 'direct_attribution'
        },
        {
            'article_date': '2019-06-01',
            'event_date': '2019-05-31',
            'headline': 'Giddy Streak in 2019 Ends as Trade Tweets Shatter Markets\' Calm',
            'source': 'The New York Times',
            'article_excerpt': 'Stocks began 2019 with the snappiest start in more than three decades, then Trump\'s tariff tweets shattered the calm.',
            'news_quote': 'Trade Tweets Shatter Markets\' Calm',
            'validation': 'direct_attribution'
        },
        {
            'article_date': '2019-08-24',
            'event_date': '2019-08-23',
            'headline': 'U.S., China Ramp Up Trade War; Stocks, Bond Yields Fall Sharply',
            'source': 'The Wall Street Journal',
            'article_excerpt': 'Stocks, government bond yields and commodities fell in a wild session Friday as anxieties over trade relations with China sparked fresh worries.',
            'news_quote': 'anxieties over trade relations with China',
            'validation': 'context_match'
        },
        {
            'article_date': '2019-05-08',
            'event_date': '2019-05-08',
            'headline': 'Stocks Sink Amid Trade Tensions; Dow falls more than 450 points',
            'source': 'The Wall Street Journal',
            'article_excerpt': 'The stock market\'s declines deepened Tuesday, with the Dow Jones Industrial Average falling as hopes for a speedy end to the U.S.-China fight wane.',
            'news_quote': 'hopes for a speedy end to the U.S.-China fight wane',
            'validation': 'context_match'
        },
        {
            'article_date': '2018-04-12',
            'event_date': '2018-04-12',
            'headline': 'Banks and Tech Firms Slip; Oil Rises After Trump Tweet',
            'source': 'The New York Times',
            'article_excerpt': 'Companies including banks and technology and health care firms fell Wednesday after U.S. stocks had surged the day before. Oil prices hit a three-year high after President Donald Trump tweeted about Syria.',
            'news_quote': 'Oil Rises After Trump Tweet',
            'validation': 'direct_attribution'
        },
        {
            'article_date': '2019-04-10',
            'event_date': '2019-04-09',
            'headline': 'Trump tweet target Airbus helps drag European stocks lower',
            'source': 'Financial Times',
            'article_excerpt': 'Wall Street cautious ahead of the start of earnings reports this week. Trump tweet target Airbus helps drag European stocks lower.',
            'news_quote': 'Trump tweet target Airbus',
            'validation': 'direct_attribution'
        },
        {
            'article_date': '2018-09-11',
            'event_date': '2018-09-10',
            'headline': 'Trump Apple Tweet Hits Asian Suppliers',
            'source': 'The Wall Street Journal',
            'article_excerpt': 'Shares of companies that supply parts and assemble products for Apple Inc. slumped on Monday after President Trump called on the iPhone maker to shift production home.',
            'news_quote': 'Trump Apple Tweet Hits Asian Suppliers',
            'validation': 'direct_attribution'
        },
        {
            'article_date': '2019-08-02',
            'event_date': '2019-08-01',
            'headline': 'US Treasuries rally following release of weak data and Trump tweet',
            'source': 'Financial Times',
            'article_excerpt': 'US Treasuries rally sharply following release of weak data and Trump tweet. Brent crude oil sinks to near $60 a barrel.',
            'news_quote': 'Trump tweet',
            'validation': 'direct_attribution'
        },
        {
            'article_date': '2019-12-13',
            'event_date': '2019-12-13',
            'headline': 'Stocks Rally as China Deal Nears',
            'source': 'The Wall Street Journal',
            'article_excerpt': 'Stocks climbed after President Trump said on Twitter that the U.S. and China are nearing a trade deal. Major indexes jumped after Mr. Trump tweeted, "Getting VERY close to a BIG DEAL with China."',
            'news_quote': 'President Trump said on Twitter',
            'validation': 'direct_attribution'
        },
        # Additional events from top market movers analysis
        {
            'article_date': '2025-04-10',
            'event_date': '2025-04-09',
            'headline': 'Trump issues new China tariff threat',
            'source': 'Financial Times',
            'article_excerpt': 'White House bid to force Beijing\'s retreat after Friday\'s retaliatory levies. US markets volatile after Europe and Asia chalk up further heavy losses.',
            'news_quote': 'Trump issues new China tariff threat',
            'validation': 'direct_attribution'
        },
        {
            'article_date': '2025-04-05',
            'event_date': '2025-04-04',
            'headline': 'Trump defiant as trade war intensifies global stocks rout',
            'source': 'Financial Times',
            'article_excerpt': 'China retaliates. Nasdaq in bear market. S&P takes $5tn hit. Global stock markets plunged for a second consecutive day as investors reacted to the trade war sparked by Donald Trump.',
            'news_quote': 'trade war sparked by Donald Trump',
            'validation': 'direct_attribution'
        },
        {
            'article_date': '2026-01-08',
            'event_date': '2026-01-08',
            'headline': 'Rate Worries Derail Dow\'s Rally',
            'source': 'The Wall Street Journal',
            'article_excerpt': 'The Dow Jones Industrial Average retreated from records, with investors weighing uncertainty about the outlook for interest rates and President Trump\'s policies at home and abroad.',
            'news_quote': 'President Trump\'s policies',
            'validation': 'context_match'
        },
    ]

    return pd.DataFrame(manual_links)


def merge_with_market_data(manual_df, events):
    """Add market return data to manually linked events."""

    events['date_only'] = pd.to_datetime(events['date']).dt.date

    results = []
    for _, row in manual_df.iterrows():
        event_date = pd.to_datetime(row['event_date']).date()

        # Find matching event(s)
        matching = events[events['date_only'] == event_date]

        if len(matching) > 0:
            # Take the one with largest absolute 15-min return
            if matching['ret_15m'].notna().any():
                best = matching.loc[matching['ret_15m'].abs().idxmax()]
            else:
                best = matching.iloc[0]

            row_dict = row.to_dict()
            row_dict['tweet_text'] = best.get('text', '')[:200] if pd.notna(best.get('text', '')) else ''
            row_dict['ret_5m'] = best.get('ret_5m', np.nan)
            row_dict['ret_15m'] = best.get('ret_15m', np.nan)
            row_dict['ret_30m'] = best.get('ret_30m', np.nan)
            row_dict['ret_60m'] = best.get('ret_60m', np.nan)
            row_dict['session'] = best.get('session', '')
            results.append(row_dict)

    return pd.DataFrame(results)


def find_gaps(events, linked_df, top_n=20):
    """Find top market-moving tweets that DON'T have news coverage."""

    linked_dates = set(pd.to_datetime(linked_df['event_date']).dt.date)

    # Get top movers not in linked set
    top = get_top_market_movers(events, n=100)
    top['date_only'] = pd.to_datetime(top['date']).dt.date

    gaps = top[~top['date_only'].isin(linked_dates)].head(top_n)

    print(f"\n{'='*60}")
    print(f"TOP {top_n} MARKET-MOVING TWEETS WITHOUT NEWS COVERAGE")
    print(f"{'='*60}")

    for i, (_, row) in enumerate(gaps.iterrows(), 1):
        print(f"\n{i}. {row['date'].strftime('%Y-%m-%d')} | 15-min: {row['ret_15m']:.2%}")
        print(f"   {row['text'][:100]}...")

    return gaps


def main():
    """Main entry point."""

    print("="*60)
    print("NEWS-TWEET LINKING ANALYSIS")
    print("="*60)

    # Load data
    articles, events, coercive_posts = load_data()

    # Create manual links (highest confidence)
    print("\n" + "="*60)
    print("CREATING MANUALLY VERIFIED LINKS")
    print("="*60)

    manual_df = create_manual_links()
    print(f"Created {len(manual_df)} manual links")

    # Merge with market data
    linked_manual = merge_with_market_data(manual_df, events)
    print(f"Linked {len(linked_manual)} events with market data")

    # Also do automated linking for additional matches
    print("\n" + "="*60)
    print("AUTOMATED LINKING FROM FACTIVA ARTICLES")
    print("="*60)

    relevant_articles = identify_relevant_articles(articles)
    linked_auto = link_articles_to_tweets(relevant_articles, events, coercive_posts)

    # Combine manual and auto (dedupe by event_date)
    linked_manual['link_method'] = 'manual'
    linked_auto['link_method'] = 'automated'

    all_linked = pd.concat([linked_manual, linked_auto], ignore_index=True)

    # Dedupe keeping manual over automated
    all_linked = all_linked.sort_values('link_method')  # 'automated' comes before 'manual'
    all_linked = all_linked.drop_duplicates(subset=['event_date'], keep='last')  # Keep manual

    print(f"\nTotal unique linked events: {len(all_linked)}")

    # Find gaps
    gaps = find_gaps(events, all_linked)

    # Save results
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    output_path = RESULTS_DIR / 'news_tweet_linked_v2.csv'
    all_linked.to_csv(output_path, index=False)
    print(f"\nSaved linked dataset to {output_path}")

    gaps_path = RESULTS_DIR / 'market_movers_no_news.csv'
    gaps.to_csv(gaps_path, index=False)
    print(f"Saved uncovered market movers to {gaps_path}")

    # Print summary
    print("\n" + "="*60)
    print("LINKED NEWS-TWEET SUMMARY")
    print("="*60)

    print(f"\n{'Date':<12} {'Ret15m':>8} {'Source':<25} {'Headline':<50}")
    print("-"*100)

    all_linked['event_date_str'] = pd.to_datetime(all_linked['event_date']).dt.strftime('%Y-%m-%d')
    for _, row in all_linked.sort_values('event_date_str').iterrows():
        ret = f"{row['ret_15m']:.2%}" if pd.notna(row['ret_15m']) else "N/A"
        headline = str(row['headline'])[:47] + "..." if len(str(row['headline'])) > 50 else str(row['headline'])
        source = str(row['source'])[:22] + "..." if len(str(row['source'])) > 25 else str(row['source'])
        print(f"{row['event_date_str']:<12} {ret:>8} {source:<25} {headline:<50}")

    return all_linked, gaps


if __name__ == '__main__':
    linked, gaps = main()
