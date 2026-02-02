#!/usr/bin/env python3
"""Quick 100-post test to estimate costs."""

import os
import time
import pandas as pd
from pathlib import Path
from openai import OpenAI

# Check API key
if not os.environ.get('OPENAI_API_KEY'):
    print('ERROR: OPENAI_API_KEY not set')
    print('Run: export OPENAI_API_KEY="your-key"')
    exit(1)

print('API key found, starting test...')

# Load data
DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump/output')
df = pd.read_parquet(DATA_DIR / 'all_trump_posts.parquet')
print(f'Loaded {len(df):,} posts')

# Test with 100 non-empty posts
test_df = df[df['text'].notna() & (df['text'] != '') & (df['text'] != 'nan')].head(100)
print(f'Testing with {len(test_df)} non-empty posts')

# Initialize client
client = OpenAI()

PROMPT = '''Classify this social media post as either COERCIVE or NOT_COERCIVE.

COERCIVE means the post contains:
- Threats against foreign nations, leaders, or entities
- Economic coercion (tariff threats, sanctions threats, trade war rhetoric)
- Military threats or warnings
- Ultimatums or demands with implied consequences toward other countries

Post: "{text}"

Respond with ONLY one word: COERCIVE or NOT_COERCIVE'''

# Run test
results = []
total_input_tokens = 0
total_output_tokens = 0
start_time = time.time()

for i, (_, row) in enumerate(test_df.iterrows()):
    text = str(row['text'])[:2000]

    try:
        response = client.chat.completions.create(
            model='gpt-4o-mini',  # Cheap model for testing
            max_tokens=10,
            messages=[{'role': 'user', 'content': PROMPT.format(text=text)}]
        )

        result = response.choices[0].message.content.strip().upper()
        is_coercive = 'COERCIVE' in result and 'NOT' not in result

        total_input_tokens += response.usage.prompt_tokens
        total_output_tokens += response.usage.completion_tokens

        results.append({'result': result, 'is_coercive': is_coercive, 'text': text[:80]})

        if (i + 1) % 20 == 0:
            print(f'  Processed {i+1}/100...')

    except Exception as e:
        print(f'  Error on post {i}: {e}')
        results.append({'result': 'ERROR', 'is_coercive': False, 'text': text[:80]})

elapsed = time.time() - start_time
coercive_count = sum(1 for r in results if r['is_coercive'])

print()
print('=' * 50)
print('TEST RESULTS')
print('=' * 50)
print(f'Posts processed: {len(results)}')
print(f'Time elapsed: {elapsed:.1f}s ({len(results)/elapsed:.1f} posts/sec)')
print(f'Coercive posts found: {coercive_count}')
print()
print(f'Token usage:')
print(f'  Input tokens: {total_input_tokens:,}')
print(f'  Output tokens: {total_output_tokens:,}')
print(f'  Avg input/post: {total_input_tokens/len(results):.0f}')
print()
print('Cost estimate (gpt-4o-mini pricing: $0.15/1M in, $0.60/1M out):')
input_cost = total_input_tokens / 1_000_000 * 0.15
output_cost = total_output_tokens / 1_000_000 * 0.60
print(f'  Input: ${input_cost:.4f}')
print(f'  Output: ${output_cost:.4f}')
print(f'  Total for 100 posts: ${input_cost + output_cost:.4f}')
print()
print('Projected cost for all 85,563 posts:')
projected = (input_cost + output_cost) * 855.63
print(f'  ${projected:.2f}')
print()
print('Sample coercive posts found:')
for r in results:
    if r['is_coercive']:
        print(f'  - {r["text"]}...')
