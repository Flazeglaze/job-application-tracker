"""Import SEEK 'application submitted' confirmation emails into the tracker database.

Usage:  python import_seek_emails.py path/to/folder_or_file
Accepts a folder of .eml files, a single .eml file, or a .mbox file (e.g. from Google Takeout).
"""
import mailbox
import re
import sys
from datetime import timezone
from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from tracker import connect

NZ = ZoneInfo("Pacific/Auckland")
SEEK_SENDER = "seek.co.nz"
SUBJECT_HINT = "application was successfully submitted"

# The company name can't contain brackets or '%' (this stops a match from running into links
# or template text), and the real sentence starts with a capital "Your".
ROLE = r"(.{1,200}?)"
COMPANY = r"([^\[\]%]{1,120}?)"
# Preferred pattern: the sentence ends right before "Each employer's ..."
MAIN = re.compile(
    r"Your application for\s+" + ROLE + r"\s+was\s+successfully submitted to\s+" + COMPANY + r"\.\s+Each employer",
    re.DOTALL,
)
# Fallback if SEEK changes the next sentence
FALLBACK = re.compile(
    r"Your application for\s+" + ROLE + r"\s+was\s+successfully submitted to\s+" + COMPANY + r"\.(?:\s|$)",
    re.DOTALL,
)


def clean(text):
    return re.sub(r"\s+", " ", text).strip()


def parse_message(msg):
    """Return (company, role, date_applied) or None if this isn't a SEEK confirmation."""
    sender = str(msg.get("From", "")).lower()
    subject = str(msg.get("Subject", "")).lower()
    if SEEK_SENDER not in sender or SUBJECT_HINT not in subject:
        return None
    body = msg.get_body(preferencelist=("plain",))
    if body is None:
        return None
    text = body.get_content()
    match = MAIN.search(text) or FALLBACK.search(text)
    if not match:
        return None
    role, company = clean(match.group(1)), clean(match.group(2))
    sent = parsedate_to_datetime(str(msg["Date"]))
    if sent.tzinfo is None:
        sent = sent.replace(tzinfo=timezone.utc)
    date_applied = sent.astimezone(NZ).date().isoformat()  # NZ local date
    return company, role, date_applied


def load_messages(path):
    path = Path(path)
    if path.is_dir():
        for f in sorted(path.glob("*.eml")):
            with open(f, "rb") as fh:
                yield f.name, BytesParser(policy=policy.default).parse(fh)
    elif path.suffix.lower() == ".mbox":
        for i, m in enumerate(mailbox.mbox(str(path))):
            yield f"message {i + 1}", BytesParser(policy=policy.default).parsebytes(m.as_bytes())
    else:
        with open(path, "rb") as fh:
            yield path.name, BytesParser(policy=policy.default).parse(fh)


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return
    conn = connect()
    added = skipped = unreadable = 0
    for name, msg in load_messages(sys.argv[1]):
        parsed = parse_message(msg)
        if parsed is None:
            unreadable += 1
            print(f"Skipped (not a recognised SEEK confirmation): {name}")
            continue
        company, role, applied = parsed
        exists = conn.execute(
            "SELECT 1 FROM applications WHERE company = ? AND role = ? AND date_applied = ?",
            (company, role, applied),
        ).fetchone()
        if exists:
            skipped += 1
            continue
        conn.execute(
            "INSERT INTO applications (company, role, date_applied, status, source, notes) "
            "VALUES (?, ?, ?, 'Applied', 'Seek', 'Imported from confirmation email')",
            (company, role, applied),
        )
        added += 1
        print(f"Added: {role} at {company} ({applied})")
    conn.commit()
    conn.close()
    print(f"\nDone. Added {added}, already in database {skipped}, not recognised {unreadable}.")


if __name__ == "__main__":
    main()
