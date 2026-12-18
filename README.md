# Job Application Tracker

A small command-line tracker for job applications. It stores applications and
their statuses in a local SQLite database, and can import applications from
SEEK confirmation emails.

## Requirements

- Python 3.9 or newer
- On Windows, install `tzdata` for the `Pacific/Auckland` time zone:

  ```powershell
  pip install tzdata
  ```

## Run the tracker

From the project directory, run:

```powershell
python tracker.py
```

The menu lets you add an application, list applications, update a status, and
view a summary. The database (`applications.db`) is created in the current
directory the first time the tracker runs.

## Getting SEEK emails

In Gmail, search from:noreply@s.seek.co.nz, then either download individual messages as .eml files or export a labelled set with Google Takeout (gives an .mbox file).

## Import SEEK confirmations

Pass a mailbox file, a single `.eml` file, or a folder of `.eml` files to the
importer:

```powershell
python import_seek_emails.py "path\to\Seek.mbox"
```

For example, to import a mailbox stored in an `emails` folder:

```powershell
python import_seek_emails.py "emails\Seek.mbox"
```

The importer adds recognized applications with the `Applied` status and
skips duplicates. It prints a count of added, already-imported, and
unrecognized messages.

## Example

The screenshot uses fictional sample output; it contains no mailbox content or
real employer names.

![Sample tracker menu and summary](docs/tracker-sample.svg)

## Tools used

- Python
- SQLite (`sqlite3`)
- Python's `email` and `mailbox` modules for parsing email and mbox files
- Regular expressions for recognizing SEEK confirmation text

## Limitations

- The importer only recognizes SEEK application-submitted confirmation emails.
  It does not import confirmations from other job sites or general email.
- Email parsing depends on the sender, subject, and message wording matching
  the patterns in the importer. Changes to SEEK's email format may require
  updates.
- The tool is a local command-line tracker; it does not sync or back up data.
