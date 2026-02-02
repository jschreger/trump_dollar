#!/usr/bin/env python3
"""Test 100 posts from the political era (2017+) to validate classifier."""

import os
import time
import pandas as pd
from pathlib import Path
from openai import OpenAI

if not os.environ.get('OPENAI_API_KEY'):
    print('ERROR: OPENAI_API_KEY not set')
    exit(1)

print('Testing classifier on political-era posts (2017+)...')

# Load data
DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump/output')
df = pd.read_parquet(DATA_DIR / 'all_trump_posts.parquet')

# Filter to first term (2017-2021) - most likely to have coercive content
political_df = df[df['term'] == 'first_term']
political_df = political_df[political_df['text'].notna() & (political_df['text'] != '') & (political_df['text'] != 'nan')]
print(f'Found {len(political_df):,} first-term posts')

# Sample 100 random posts
test_df = political_df.sample(100, random_state=42)

client = OpenAI()

PROMPT = '''Classify this social media post as either COERCIVE or NOT_COERCIVE.

COERCIVE means the post contains:
- Threats against foreign nations, leaders, or entities
- Economic coercion (tariff threats, sanctions threats, trade war rhetoric)
- Military threats or warnings
- Ultimatums or demands with implied consequences toward other countries

Post: "{text}"

Respond with ONLY one word: COERCIVE or NOT_COERCIVE'''

results = []
start_time = time.time()

for i, (_, row) in enumerate(test_df.iterrows()):
    text = str(row['text'])[:2000]

    try:
        response = client.chat.completions.create(
            model='gpt-4o-mini',
            max_tokens=10,
            messages=[{'role': 'user', 'content': PROMPT.format(text=text)}]
        )
        result = response.choices[0].message.content.strip().upper()
        is_coercive = 'COERCIVE' in result and 'NOT' not in result
        results.append({'result': result, 'is_coercive': is_coercive, 'text': text[:100], 'date': str(row['timestamp_utc'])[:10]})

        if (i + 1) % 20 == 0:
            print(f'  Processed {i+1}/100...')
    except Exception as e:
        print(f'  Error: {e}')
        results.append({'result': 'ERROR', 'is_coercive': False, 'text': text[:100], 'date': ''})

elapsed = time.time() - start_time
coercive_count = sum(1 for r in results if r['is_coercive'])

print()
print('=' * 60)
print('RESULTS (First Term 2017-2021 Sample)')
print('=' * 60)
print(f'Posts processed: {len(results)}')
print(f'Coercive posts: {coercive_count} ({100*coercive_count/len(results):.0f}%)')
print(f'Time: {elapsed:.1f}s')

if coercive_count > 0:
    print()
    print('COERCIVE POSTS FOUND:')
    print('-' * 60)
    for r in results:
        if r['is_coercive']:
            print(f'[{r["date"]}] {r["text"]}...')
            print()
else:
    print()
    print('No coercive posts found - showing sample of what was classified:')
    for r in results[:5]:
        print(f'  [{r["date"]}] {r["text"][:60]}...')
