#!/usr/bin/env python3
"""
Scraper for r/ProductHunters subreddit to find threads with Product Hunt links.
Collects data from the last 2 days and exports to XLSX.
"""

import requests
import json
import time
from datetime import datetime, timedelta
import re
from urllib.parse import urljoin
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows

# Product Hunt URL patterns
PH_PATTERNS = [
    r'https?://(?:www\.)?producthunt\.com/(?:products|posts)/[^\s\)"\'\]<>]*',
]

def compile_ph_patterns():
    """Compile regex patterns for Product Hunt links."""
    return [re.compile(pattern, re.IGNORECASE) for pattern in PH_PATTERNS]

def find_ph_links(text):
    """Find all Product Hunt links in text."""
    if not text:
        return []

    ph_patterns = compile_ph_patterns()
    links = []

    for pattern in ph_patterns:
        matches = pattern.findall(text)
        links.extend(matches)

    return list(set(links))  # Remove duplicates

def fetch_subreddit_posts(subreddit, limit=100, time_filter='week'):
    """Fetch posts from subreddit using Reddit JSON API."""
    url = f'https://www.reddit.com/r/{subreddit}/new.json'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    all_posts = []
    after = None

    try:
        for attempt in range(3):
            try:
                params = {
                    'limit': 100,
                    'sort': 'new'
                }
                if after:
                    params['after'] = after

                print(f"Fetching posts (attempt {attempt + 1})...")
                response = requests.get(url, headers=headers, params=params, timeout=10)

                if response.status_code == 429:  # Rate limit
                    wait_time = int(response.headers.get('x-ratelimit-reset', int(time.time()) + 60)) - int(time.time())
                    wait_time = max(1, wait_time)
                    print(f"Rate limited. Waiting {wait_time} seconds...")
                    time.sleep(wait_time)
                    continue

                response.raise_for_status()
                data = response.json()

                if 'data' not in data or 'children' not in data['data']:
                    print("No more posts available.")
                    break

                posts = data['data']['children']
                for post in posts:
                    all_posts.append(post['data'])

                after = data['data'].get('after')
                if not after:
                    break

                # Small delay between requests
                time.sleep(0.5)

                if len(all_posts) >= limit:
                    break

            except requests.exceptions.RequestException as e:
                print(f"Request error: {e}. Retrying...")
                time.sleep(2 ** attempt)
                continue

    except Exception as e:
        print(f"Error fetching posts: {e}")

    return all_posts[:limit]

def fetch_post_comments(post_id, limit=100):
    """Fetch comments from a post."""
    url = f'https://www.reddit.com/r/ProductHunters/comments/{post_id}.json'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    try:
        params = {'limit': limit, 'sort': 'best', 'depth': 2}
        response = requests.get(url, headers=headers, params=params, timeout=10)

        if response.status_code == 429:
            wait_time = int(response.headers.get('x-ratelimit-reset', int(time.time()) + 60)) - int(time.time())
            time.sleep(max(1, wait_time))
            return fetch_post_comments(post_id, limit)

        response.raise_for_status()
        data = response.json()

        comments = []
        if isinstance(data, list) and len(data) > 1:
            comments_data = data[1]['data']['children']
            for comment in comments_data:
                if comment['kind'] == 't1':  # Comment
                    comments.append(comment['data'])

        return comments

    except Exception as e:
        print(f"Error fetching comments for {post_id}: {e}")
        return []

def filter_recent_posts(posts, hours=48):
    """Filter posts from last N hours."""
    cutoff_time = datetime.now() - timedelta(hours=hours)
    cutoff_timestamp = cutoff_time.timestamp()

    recent = []
    for post in posts:
        post_time = datetime.fromtimestamp(post['created_utc'])
        if post_time.timestamp() > cutoff_timestamp:
            recent.append(post)

    return recent

def process_posts(posts):
    """Process posts and find those with Product Hunt links."""
    results = []

    now = datetime.now()
    cutoff_time = now - timedelta(hours=48)
    cutoff_timestamp = cutoff_time.timestamp()

    for idx, post in enumerate(posts):
        # Check if post is within last 2 days
        if post['created_utc'] < cutoff_timestamp:
            continue

        print(f"Processing post {idx + 1}/{len(posts)}: {post['title'][:50]}...")

        # Look for PH links in title and body
        title = post.get('title', '')
        body = post.get('selftext', '')

        ph_links_in_post = find_ph_links(title) + find_ph_links(body)

        # If found in post, add to results
        if ph_links_in_post:
            for ph_link in ph_links_in_post:
                results.append({
                    'title': title,
                    'reddit_url': f"https://www.reddit.com{post['permalink']}",
                    'date': datetime.fromtimestamp(post['created_utc']).strftime('%Y-%m-%d %H:%M:%S'),
                    'author': post.get('author', '[deleted]'),
                    'ph_link': ph_link,
                    'location': 'Post (title/body)'
                })

        # Fetch and check comments
        if post['num_comments'] > 0:
            comments = fetch_post_comments(post['id'], limit=50)

            for comment in comments:
                comment_text = comment.get('body', '')
                ph_links_in_comment = find_ph_links(comment_text)

                if ph_links_in_comment:
                    for ph_link in ph_links_in_comment:
                        # Avoid duplicates if already found in post
                        if not any(r['ph_link'] == ph_link and r['reddit_url'] == f"https://www.reddit.com{post['permalink']}" and r['location'] == 'Post (title/body)' for r in results):
                            results.append({
                                'title': title,
                                'reddit_url': f"https://www.reddit.com{post['permalink']}",
                                'date': datetime.fromtimestamp(post['created_utc']).strftime('%Y-%m-%d %H:%M:%S'),
                                'author': post.get('author', '[deleted]'),
                                'ph_link': ph_link,
                                'location': 'Comment'
                            })

            # Small delay between comment requests
            time.sleep(0.5)

    return results

def export_to_xlsx(results, filename='product_hunt_reddit_threads.xlsx'):
    """Export results to XLSX file."""
    if not results:
        print("No results to export.")
        return

    # Create DataFrame
    df = pd.DataFrame(results)

    # Reorder columns
    column_order = ['title', 'reddit_url', 'date', 'author', 'ph_link', 'location']
    df = df[column_order]

    # Rename columns for display
    df.columns = ['Заголовок', 'URL Reddit-треда', 'Дата публикации', 'Автор', 'Ссылка на Product Hunt', 'Где обнаружена']

    # Export to Excel with formatting
    wb = Workbook()
    ws = wb.active
    ws.title = 'Product Hunt Threads'

    # Add headers
    for col_idx, column_name in enumerate(df.columns, 1):
        cell = ws.cell(row=1, column=col_idx, value=column_name)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Add data
    for row_idx, row in enumerate(dataframe_to_rows(df, index=False, header=False), 2):
        for col_idx, value in enumerate(row, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

    # Adjust column widths
    ws.column_dimensions['A'].width = 50
    ws.column_dimensions['B'].width = 60
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 20
    ws.column_dimensions['E'].width = 60
    ws.column_dimensions['F'].width = 25

    # Adjust row heights
    ws.row_dimensions[1].height = 25
    for row_idx in range(2, len(df) + 2):
        ws.row_dimensions[row_idx].height = 30

    # Save
    wb.save(filename)
    print(f"\nResults exported to {filename}")
    print(f"Total records: {len(df)}")

def main():
    """Main function."""
    print("Starting r/ProductHunters scraper...")
    print("=" * 60)

    # Fetch posts
    print("\n1. Fetching posts from r/ProductHunters (last 2 days)...")
    posts = fetch_subreddit_posts('ProductHunters', limit=500)
    print(f"   Fetched {len(posts)} posts")

    # Filter recent posts
    recent_posts = filter_recent_posts(posts, hours=48)
    print(f"   Found {len(recent_posts)} posts from last 2 days")

    # Process posts
    print("\n2. Processing posts and searching for Product Hunt links...")
    results = process_posts(recent_posts)

    if not results:
        print("   No Product Hunt links found!")
    else:
        print(f"   Found {len(results)} Product Hunt references")

    # Export results
    print("\n3. Exporting results to XLSX...")
    export_to_xlsx(results)

    print("\n" + "=" * 60)
    print("Done!")

if __name__ == '__main__':
    main()
