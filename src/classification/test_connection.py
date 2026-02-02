#!/usr/bin/env python3
"""Test OpenAI connection with detailed error info."""

import os
import traceback
from openai import OpenAI

# Check API key format
key = os.environ.get('OPENAI_API_KEY', '')
print(f"API key length: {len(key)}")
print(f"API key prefix: {key[:10]}..." if len(key) > 10 else "Key too short")

# Check for common key patterns
if key.startswith('sk-proj-'):
    print("Key type: Project key (standard)")
elif key.startswith('sk-svcacct-'):
    print("Key type: Service account key")
elif key.startswith('sk-'):
    print("Key type: Legacy/standard key")
else:
    print("Key type: Unknown format - might not be an OpenAI key")

print()

# Try simple request with full error details
client = OpenAI()

try:
    print("Attempting API call...")
    response = client.chat.completions.create(
        model='gpt-4o-mini',
        max_tokens=5,
        messages=[{'role': 'user', 'content': 'Say hello'}]
    )
    print(f"Success! Response: {response.choices[0].message.content}")
except Exception as e:
    print(f"Error type: {type(e).__name__}")
    print(f"Error message: {e}")
    print()
    print("Full traceback:")
    traceback.print_exc()

    # Check if it's a network issue
    print()
    print("Checking network connectivity...")
    import urllib.request
    try:
        urllib.request.urlopen('https://api.openai.com', timeout=5)
        print("  Can reach api.openai.com")
    except Exception as net_e:
        print(f"  Cannot reach api.openai.com: {net_e}")
