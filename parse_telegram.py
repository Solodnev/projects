#!/usr/bin/env python3
"""
Telegram group message parser.
Parses all messages from https://t.me/producthackers starting from 2026-02-01
and saves them to a CSV/Excel table with sender info.

Requirements:
    pip install -r requirements.txt

Setup:
    1. Get your API credentials at https://my.telegram.org
    2. Set environment variables:
         export TG_API_ID=your_api_id
         export TG_API_HASH=your_api_hash
    3. Run the script and authenticate via phone number on first run.
"""

import asyncio
import csv
import os
import sys
from datetime import datetime, timezone

from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.types import User, Channel, Chat

# ── Configuration ──────────────────────────────────────────────────────────────
API_ID         = 22251451
API_HASH       = "08dde1a1f68703496b057aa2fb53aa42"
STRING_SESSION = "1ApWapzMBu6Ttk5DwT9aRrR120xaJXe7C4tRrTDFG7sEAJySXuwpxEfR8wvWj01L7Qgne9xt41RnmTKAyetOLugxHn05SXqx5mayWA5Si0cEfxnI0aZE--HkAeG7p8GcU8OZFf05Cjozb8tIBPlX9UCI3eZag9yj6x4hF9U2DYJtaL-ZAWl1ooplnZBA7rjdNI0hOe_cnMOLuMxhlYXS-KVKifGRGISTwWe26QeAUk-y3liIA-B3Rl0bubQPU2hdbRYrtoclG0f9uCNolGjyNyMumIk5Ta9VHwYeRdyV1YOu3oiQKZkm6nBMqsfeQFciVs0frHUlTIvf5_29ZgQQcXX51CXnSxu0="

GROUP_URL   = "https://t.me/producthackers"
GROUP_ALIAS = "producthackers"

# Parse messages starting from this date (UTC)
DATE_FROM = datetime(2026, 2, 1, tzinfo=timezone.utc)

OUTPUT_CSV   = "producthackers_messages.csv"
OUTPUT_EXCEL = "producthackers_messages.xlsx"  # written only if openpyxl available

CSV_FIELDS = ["date", "sender_name", "username", "profile_link", "message_text", "message_id", "message_link"]
# ───────────────────────────────────────────────────────────────────────────────


def build_profile_link(username: str | None, user_id: int | None) -> str:
    """Return a clickable Telegram link for a user."""
    if username:
        return f"https://t.me/{username}"
    if user_id:
        return f"tg://user?id={user_id}"
    return ""


def sender_info(sender) -> tuple[str, str, str]:
    """Extract (full_name, username, profile_link) from a sender entity."""
    if sender is None:
        return ("Unknown", "", "")

    if isinstance(sender, User):
        parts = filter(None, [sender.first_name, sender.last_name])
        full_name = " ".join(parts) or "Unknown"
        username  = sender.username or ""
        link      = build_profile_link(sender.username, sender.id)
        return (full_name, username, link)

    if isinstance(sender, (Channel, Chat)):
        title    = getattr(sender, "title", "") or "Unknown"
        username = getattr(sender, "username", "") or ""
        link     = build_profile_link(username, sender.id)
        return (title, username, link)

    return ("Unknown", "", "")


async def parse_group(client: TelegramClient) -> list[dict]:
    """Iterate through the group messages and collect rows."""
    rows: list[dict] = []

    entity = await client.get_entity(GROUP_ALIAS)

    print(f"Connected to: {getattr(entity, 'title', GROUP_ALIAS)}")
    print(f"Fetching messages from {DATE_FROM.date()} …")

    async for message in client.iter_messages(entity, reverse=True, offset_date=DATE_FROM):
        # iter_messages with reverse=True + offset_date gives messages >= DATE_FROM in order
        if message.date < DATE_FROM:
            continue

        name, username, link = sender_info(message.sender)
        text = (message.text or "").strip()

        msg_link = (
            f"https://t.me/{GROUP_ALIAS}/{message.id}"
            if hasattr(entity, "username") and entity.username
            else f"tg://privatepost?channel={entity.id}&post={message.id}"
        )

        rows.append({
            "date":         message.date.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "sender_name":  name,
            "username":     username,
            "profile_link": link,
            "message_text": text,
            "message_id":   message.id,
            "message_link": msg_link,
        })

        if len(rows) % 100 == 0:
            print(f"  … {len(rows)} messages collected (last: {message.date.date()})")

    return rows


def save_csv(rows: list[dict], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"CSV saved  → {path}")


def save_excel(rows: list[dict], path: str) -> None:
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
    except ImportError:
        print("openpyxl not installed — skipping Excel output.")
        return

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Messages"

    # Header style
    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(bold=True, color="FFFFFF", size=11)

    headers = {
        "date":         "Date (UTC)",
        "sender_name":  "Sender Name",
        "username":     "Username",
        "profile_link": "Profile Link",
        "message_text": "Message Text",
        "message_id":   "Message ID",
        "message_link": "Message Link",
    }

    for col_idx, (field, label) in enumerate(headers.items(), start=1):
        cell = ws.cell(row=1, column=col_idx, value=label)
        cell.fill   = header_fill
        cell.font   = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Data rows
    for row_idx, row in enumerate(rows, start=2):
        for col_idx, field in enumerate(CSV_FIELDS, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=row[field])
            cell.alignment = Alignment(wrap_text=True, vertical="top")

            # Make links clickable
            if field in ("profile_link", "message_link") and row[field].startswith("http"):
                cell.hyperlink = row[field]
                cell.font = Font(color="0563C1", underline="single")

    # Column widths
    col_widths = [20, 25, 20, 35, 80, 12, 45]
    for i, width in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width

    # Freeze header row
    ws.freeze_panes = "A2"

    wb.save(path)
    print(f"Excel saved → {path}")


async def main() -> None:
    async with TelegramClient(StringSession(STRING_SESSION), API_ID, API_HASH) as client:
        rows = await parse_group(client)

    if not rows:
        print("No messages found for the specified period.")
        sys.exit(0)

    print(f"\nTotal messages collected: {len(rows)}")
    save_csv(rows, OUTPUT_CSV)
    save_excel(rows, OUTPUT_EXCEL)


if __name__ == "__main__":
    asyncio.run(main())
