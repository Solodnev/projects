#!/usr/bin/env python3
"""
LinkedIn Group Post Parser.

Parses all posts from https://www.linkedin.com/groups/14009305/
starting from 2026-01-01 and saves them to a CSV / Excel table with:
  date, sender_name, nickname, profile_link, post_text

Requirements:
    pip install -r requirements.txt
    playwright install chromium

Setup:
    1. Log in to linkedin.com in your browser (Chrome/Firefox/Edge).
    2. Open DevTools  →  Application (or Storage)  →  Cookies  →  linkedin.com
    3. Copy the VALUE of the cookie named  'li_at'.
    4. Set the environment variable and run:
         export LI_AT="your_li_at_value_here"
         python parse_linkedin.py

Output:
    linkedin_group_posts.csv
    linkedin_group_posts.xlsx
"""

import csv
import os
import re
import sys
import time
from datetime import date, datetime, timedelta, timezone

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from playwright.sync_api import TimeoutError as PWTimeout
from playwright.sync_api import sync_playwright

# ── Configuration ─────────────────────────────────────────────────────────────
LI_AT = os.environ.get("LI_AT", "")          # LinkedIn 'li_at' session cookie

GROUP_URL = "https://www.linkedin.com/groups/14009305/"

# Collect posts published on or after this date
DATE_FROM = date(2026, 1, 1)

OUTPUT_CSV   = "linkedin_group_posts.csv"
OUTPUT_EXCEL = "linkedin_group_posts.xlsx"

CSV_FIELDS = ["date", "sender_name", "nickname", "profile_link", "post_text"]

# How many consecutive scroll attempts without new posts before giving up
MAX_IDLE_SCROLLS = 5

# Seconds to wait after each scroll for new content to load
SCROLL_PAUSE = 2.5
# ─────────────────────────────────────────────────────────────────────────────


def parse_relative_date(text: str) -> date | None:
    """
    Convert LinkedIn relative date strings to a date object.

    LinkedIn uses formats such as:
      "2 hours ago", "3 days ago", "1 week ago", "2 weeks ago",
      "1 month ago", "2 months ago", "2h", "3d", "1w", "2w", "1mo"
    and sometimes absolute: "Jan 5, 2026", "January 5, 2026"
    """
    text = (text or "").strip().lower()
    if not text:
        return None

    today = datetime.now(timezone.utc).date()

    patterns: list[tuple[str, callable]] = [
        # Verbose English: "X minutes/hours/days/weeks/months/years ago"
        (r"(\d+)\s*(?:minute|min)s?\s*ago",  lambda n: today),
        (r"(\d+)\s*(?:hour|hr)s?\s*ago",     lambda n: today),
        (r"(\d+)\s*days?\s*ago",              lambda n: today - timedelta(days=int(n))),
        (r"(\d+)\s*weeks?\s*ago",             lambda n: today - timedelta(weeks=int(n))),
        (r"(\d+)\s*months?\s*ago",            lambda n: today - timedelta(days=int(n) * 30)),
        (r"(\d+)\s*years?\s*ago",             lambda n: today - timedelta(days=int(n) * 365)),
        # Short format: "2w", "3d", "1mo", "4h", "5yr"
        (r"^(\d+)h$",    lambda n: today),
        (r"^(\d+)d$",    lambda n: today - timedelta(days=int(n))),
        (r"^(\d+)w$",    lambda n: today - timedelta(weeks=int(n))),
        (r"^(\d+)mo$",   lambda n: today - timedelta(days=int(n) * 30)),
        (r"^(\d+)yr?$",  lambda n: today - timedelta(days=int(n) * 365)),
    ]

    for pattern, calc in patterns:
        m = re.search(pattern, text)
        if m:
            result = calc(m.group(1))
            return result if isinstance(result, date) else result.date()

    # Absolute dates: "Jan 5, 2026", "January 5, 2026", "2026-01-05"
    for fmt in ("%b %d, %Y", "%B %d, %Y", "%Y-%m-%d", "%b. %d, %Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass

    return None


def extract_post_date(post_el) -> date | None:
    """Extract publication date from a post element using multiple strategies."""

    # 1. <time datetime="..."> attribute (ISO format)
    time_el = post_el.query_selector("time[datetime]")
    if time_el:
        dt_attr = time_el.get_attribute("datetime") or ""
        if dt_attr:
            try:
                return datetime.fromisoformat(dt_attr.replace("Z", "+00:00")).date()
            except ValueError:
                pass

    # 2. aria-label on <time> or its parent span (LinkedIn stores "X weeks ago" here)
    for sel in [
        "time[aria-label]",
        ".update-components-actor__sub-description time",
        ".update-components-actor__sub-description span[aria-label]",
        "span.update-components-actor__sub-description",
        ".feed-shared-actor__sub-description span",
        "a.app-aware-link[href*='/feed/update/'] span",
    ]:
        el = post_el.query_selector(sel)
        if el:
            label = el.get_attribute("aria-label") or el.inner_text() or ""
            d = parse_relative_date(label.strip())
            if d:
                return d

    # 3. Any element whose aria-label contains "ago" or a date pattern
    els = post_el.query_selector_all("[aria-label]")
    for el in els:
        label = el.get_attribute("aria-label") or ""
        if "ago" in label or re.search(r"\b20\d{2}\b", label):
            d = parse_relative_date(label.strip())
            if d:
                return d

    return None


def expand_see_more(post_el) -> None:
    """Click 'see more' button inside a post to reveal the full text."""
    for sel in [
        "button.feed-shared-inline-show-more-text__see-more-less-toggle",
        "button[aria-label*='more']",
        "button.see-more",
        ".feed-shared-text__see-more",
    ]:
        btn = post_el.query_selector(sel)
        if btn:
            try:
                btn.click(timeout=2000)
                time.sleep(0.4)
            except Exception:
                pass
            return


def extract_text(post_el) -> str:
    """Extract post body text."""
    expand_see_more(post_el)
    for sel in [
        ".update-components-text .update-components-text-view",
        ".update-components-text",
        ".feed-shared-text",
        ".feed-shared-update__description",
        ".feed-shared-inline-show-more-text",
        "[data-test-id='main-feed-activity-card__commentary']",
    ]:
        el = post_el.query_selector(sel)
        if el:
            txt = el.inner_text().strip()
            if txt:
                return txt
    return ""


def extract_author(post_el) -> tuple[str, str, str]:
    """Return (sender_name, nickname, profile_link)."""
    name = ""
    profile_link = ""

    # Author anchor – LinkedIn wraps the author name in a link to their profile
    for sel in [
        ".update-components-actor__meta-link",
        ".feed-shared-actor__container-link",
        "a.app-aware-link[href*='/in/']",
        "a.app-aware-link[href*='/company/']",
        "a[href*='linkedin.com/in/']",
        "a[href*='linkedin.com/company/']",
    ]:
        el = post_el.query_selector(sel)
        if el:
            href = el.get_attribute("href") or ""
            if "/in/" in href or "/company/" in href:
                profile_link = re.sub(r"\?.*$", "", href)   # strip tracking params
                # Attempt to get name from the link text
                name_candidate = el.inner_text().strip().splitlines()[0].strip()
                if name_candidate:
                    name = name_candidate
                break

    # Fallback: dedicated name element
    if not name:
        for sel in [
            ".update-components-actor__name span[aria-hidden='true']",
            ".update-components-actor__name",
            ".feed-shared-actor__name",
            ".update-components-actor__title span[aria-hidden='true']",
        ]:
            el = post_el.query_selector(sel)
            if el:
                candidate = el.inner_text().strip().splitlines()[0].strip()
                if candidate:
                    name = candidate
                    break

    # Nickname = URL slug (/in/<slug> or /company/<slug>)
    nickname = ""
    if profile_link:
        m = re.search(r"/in/([^/?#]+)", profile_link)
        if not m:
            m = re.search(r"/company/([^/?#]+)", profile_link)
        if m:
            nickname = m.group(1)

    return name, nickname, profile_link


def scrape_posts(page) -> list[dict]:
    """
    Scroll through the group feed and collect all posts published
    on or after DATE_FROM.
    """
    rows: list[dict] = []
    seen_ids: set[str] = set()
    reached_cutoff = False
    idle_scrolls = 0

    while not reached_cutoff:
        # ── Gather all post elements currently in the DOM ──────────────────
        post_selectors = [
            "div[data-urn^='urn:li:activity']",
            "div[data-urn^='urn:li:ugcPost']",
            ".feed-shared-update-v2",
            ".occludable-update",
        ]
        posts = []
        for sel in post_selectors:
            posts = page.query_selector_all(sel)
            if posts:
                break

        new_this_scroll = 0

        for post_el in posts:
            post_id = (
                post_el.get_attribute("data-urn")
                or post_el.inner_text()[:120]
            )
            if post_id in seen_ids:
                continue
            seen_ids.add(post_id)

            post_date = extract_post_date(post_el)

            # If we can't determine the date, include it (don't skip silently)
            if post_date is None:
                # Try to infer it from the activity link in the post
                act_link = post_el.query_selector("a[href*='/feed/update/']")
                if act_link:
                    pass  # no date info in URL; leave as None

            # Stop traversal when we hit old posts
            if post_date is not None and post_date < DATE_FROM:
                reached_cutoff = True
                continue

            name, nickname, profile_link = extract_author(post_el)
            post_text = extract_text(post_el)

            rows.append({
                "date":         str(post_date) if post_date else "unknown",
                "sender_name":  name,
                "nickname":     nickname,
                "profile_link": profile_link,
                "post_text":    post_text,
            })
            new_this_scroll += 1

        if new_this_scroll == 0:
            idle_scrolls += 1
            if idle_scrolls >= MAX_IDLE_SCROLLS:
                print("  No new posts after several scrolls — stopping.")
                break
        else:
            idle_scrolls = 0
            print(f"  {len(rows)} posts collected so far…")

        if reached_cutoff:
            print(f"  Reached posts older than {DATE_FROM} — stopping.")
            break

        # ── Scroll down and wait for lazy-loaded content ───────────────────
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        time.sleep(SCROLL_PAUSE)

        # Click "Show more results" / "Load more" if present
        for btn_sel in [
            "button.scaffold-finite-scroll__load-button",
            "button[aria-label*='Load more']",
            "button[aria-label*='Show more']",
        ]:
            try:
                btn = page.query_selector(btn_sel)
                if btn and btn.is_visible():
                    btn.click()
                    time.sleep(SCROLL_PAUSE)
                    break
            except Exception:
                pass

    return rows


# ── Output helpers ─────────────────────────────────────────────────────────────

def save_csv(rows: list[dict], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"CSV   saved → {path}")


def save_excel(rows: list[dict], path: str) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "LinkedIn Group Posts"

    header_fill = PatternFill("solid", fgColor="0A66C2")   # LinkedIn blue
    header_font = Font(bold=True, color="FFFFFF", size=11)

    column_labels = {
        "date":         "Date",
        "sender_name":  "Sender Name",
        "nickname":     "Nickname (slug)",
        "profile_link": "Profile Link",
        "post_text":    "Post Text",
    }

    for col_idx, (field, label) in enumerate(column_labels.items(), start=1):
        cell = ws.cell(row=1, column=col_idx, value=label)
        cell.fill      = header_fill
        cell.font      = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for row_idx, row in enumerate(rows, start=2):
        for col_idx, field in enumerate(CSV_FIELDS, start=1):
            value = row.get(field, "")
            cell  = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(wrap_text=True, vertical="top")

            if field == "profile_link" and isinstance(value, str) and value.startswith("http"):
                cell.hyperlink = value
                cell.font      = Font(color="0563C1", underline="single")

    col_widths = [14, 28, 26, 48, 90]
    for i, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(CSV_FIELDS))}1"

    wb.save(path)
    print(f"Excel saved → {path}")


# ── Entry point ────────────────────────────────────────────────────────────────

def main() -> None:
    if not LI_AT:
        print(
            "ERROR: LinkedIn session cookie not found.\n"
            "\n"
            "Steps to get it:\n"
            "  1. Open linkedin.com in your browser and log in.\n"
            "  2. Open DevTools  (F12).\n"
            "  3. Go to: Application → Storage → Cookies → https://www.linkedin.com\n"
            "  4. Find the cookie named  'li_at'  and copy its Value.\n"
            "  5. Re-run the script with:\n"
            "       export LI_AT='<paste value here>'\n"
            "       python parse_linkedin.py\n"
        )
        sys.exit(1)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/122.0.0.0 Safari/537.36"
            ),
            viewport={"width": 1280, "height": 900},
            locale="en-US",
        )

        # Inject the LinkedIn session cookie so we're treated as logged in
        context.add_cookies([{
            "name":   "li_at",
            "value":  LI_AT,
            "domain": ".linkedin.com",
            "path":   "/",
            "secure": True,
        }])

        page = context.new_page()

        print(f"Navigating to {GROUP_URL} …")
        try:
            page.goto(GROUP_URL, wait_until="domcontentloaded", timeout=60_000)
        except PWTimeout:
            print("WARNING: Page load timed out — proceeding with whatever loaded.")

        # Detect auth-wall redirect
        current_url = page.url
        if "authwall" in current_url or "/login" in current_url or "/signup" in current_url:
            print(
                "ERROR: LinkedIn redirected to the login page.\n"
                "Your 'li_at' cookie is likely expired — please refresh it."
            )
            browser.close()
            sys.exit(1)

        print(f"Page loaded: {page.title()}")
        print(f"Collecting posts from {DATE_FROM} onward…\n")

        # Give the JS feed a moment to render
        time.sleep(3)

        rows = scrape_posts(page)
        browser.close()

    if not rows:
        print("No posts found for the specified period.")
        sys.exit(0)

    print(f"\nTotal posts collected: {len(rows)}")
    save_csv(rows, OUTPUT_CSV)
    save_excel(rows, OUTPUT_EXCEL)


if __name__ == "__main__":
    main()
