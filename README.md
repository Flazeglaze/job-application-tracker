# Job Application Tracker

A small command-line tracker for job applications. It stores applications and
their statuses in a local SQLite database, and can import applications from
SEEK confirmation emails.

## Requirements

- Python 3.9 or newer
- Install the dependencies (this includes `tzdata`, which provides the `Pacific/Auckland` time zone on Windows):

```
pip install -r requirements.txt
```

## Run the tracker

From the project directory, run:

```powershell
python tracker.py
```

The menu lets you add an application, list applications, update a status, and
view a summary. The database (`applications.db`) is created in the current
directory the first time the tracker runs.

## Try it with sample emails

The `sample_emails/` folder has two fictional confirmation emails (no real people or employers), so you can try the importer without a SEEK account:

```
python import_seek_emails.py sample_emails
python tracker.py
```

Choose **2** to list the imported applications. Run the import a second time to see duplicate detection (it will report 0 added).

## Getting your own emails

In Gmail, search `from:noreply@s.seek.co.nz subject:"application was successfully submitted"`, then either:

- open each message and choose **Download message** to save an `.eml` file, or
- apply a label to the results and export that label with Google Takeout, which gives you an `.mbox` file.

Put the files in a folder (for example `emails/`) and pass that folder or the `.mbox` file to the importer. Don't commit your own emails to GitHub; `.gitignore` excludes them.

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
