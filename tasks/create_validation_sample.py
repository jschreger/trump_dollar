#!/usr/bin/env python3
"""
Create stratified validation sample for GPT-4o-mini classification validation.

This script creates a balanced sample of 200 posts (100 coercive, 100 non-coercive)
stratified by presidential term for human coding validation.
"""

import pandas as pd
import numpy as np
import os

def main():
    # Load the classified posts
    input_path = '/Users/jms2476/Dropbox/AI_coding/Trump/output/trump_posts_presidential_classified.parquet'
    df = pd.read_parquet(input_path)

    print(f"Total posts loaded: {len(df)}")

    # Filter to only first and second term (exclude pre_office)
    df_terms = df[df['term'].isin(['first_term', 'second_term'])].copy()

    print(f"Posts in first and second term: {len(df_terms)}")
    print(f"\nDistribution by term and classification:")
    print(df_terms.groupby(['term', 'is_coercive']).size().unstack(fill_value=0))

    # Set seed for reproducibility
    np.random.seed(42)

    # Split by coercive status
    coercive_df = df_terms[df_terms['is_coercive'] == True]
    non_coercive_df = df_terms[df_terms['is_coercive'] == False]

    print(f"\nCoercive posts: {len(coercive_df)}")
    print(f"  First term: {len(coercive_df[coercive_df['term'] == 'first_term'])}")
    print(f"  Second term: {len(coercive_df[coercive_df['term'] == 'second_term'])}")

    print(f"\nNon-coercive posts: {len(non_coercive_df)}")
    print(f"  First term: {len(non_coercive_df[non_coercive_df['term'] == 'first_term'])}")
    print(f"  Second term: {len(non_coercive_df[non_coercive_df['term'] == 'second_term'])}")

    # Sample coercive posts - stratified by term (55 first, 45 second)
    coercive_first = coercive_df[coercive_df['term'] == 'first_term'].sample(55, random_state=42)
    coercive_second = coercive_df[coercive_df['term'] == 'second_term'].sample(45, random_state=42)
    coercive_sample = pd.concat([coercive_first, coercive_second])

    # Sample non-coercive posts - stratified by term (55 first, 45 second)
    non_coercive_first = non_coercive_df[non_coercive_df['term'] == 'first_term'].sample(55, random_state=42)
    non_coercive_second = non_coercive_df[non_coercive_df['term'] == 'second_term'].sample(45, random_state=42)
    non_coercive_sample = pd.concat([non_coercive_first, non_coercive_second])

    # Combine samples
    validation_sample = pd.concat([coercive_sample, non_coercive_sample])

    # Shuffle to randomize order for coders
    validation_sample = validation_sample.sample(frac=1, random_state=42).reset_index(drop=True)

    print(f"\nValidation sample created: {len(validation_sample)} posts")
    print(f"  Coercive: {validation_sample['is_coercive'].sum()}")
    print(f"  Non-coercive: {(~validation_sample['is_coercive']).sum()}")
    print(f"\nSample distribution by term:")
    print(validation_sample.groupby(['term', 'is_coercive']).size().unstack(fill_value=0))

    # Create validation spreadsheet with required columns
    validation_df = pd.DataFrame({
        'post_id': validation_sample['id'],
        'timestamp': validation_sample['timestamp_utc'],
        'term': validation_sample['term'],
        'text': validation_sample['text'],
        'gpt_classification': validation_sample['is_coercive'],
        'human_coder_1': '',
        'human_coder_2': '',
        'notes': ''
    })

    # Create output directory if needed
    output_dir = '/Users/jms2476/Dropbox/AI_coding/Trump/results'
    os.makedirs(output_dir, exist_ok=True)

    # Save to CSV
    output_path = os.path.join(output_dir, 'validation_sample.csv')
    validation_df.to_csv(output_path, index=False)

    print(f"\nValidation sample saved to: {output_path}")
    print(f"\nFirst 5 rows of validation sample:")
    print(validation_df[['post_id', 'term', 'gpt_classification', 'text']].head())

if __name__ == '__main__':
    main()
