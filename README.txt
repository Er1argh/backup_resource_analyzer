============================================================
Monthly Backup Comparator
============================================================

DESCRIPTION
-----------
This Python application compares XML backup files (one for the
current month and one for the previous month), detects newly
added resources, and sends a report via email using the local
`sendmail` MTA.

On the 28th of each month (or the nearest available day), it:
  - Locates the backup files (targeting the 27th of previous month
    and 28th of current month) with a configurable fallback window.
  - Parses XML into Resource objects (frozen dataclass).
  - Computes the set difference (new resources).
  - Filters URLs that require manual review (HTTPS always; HTTP
    only if it has a path/query/fragment).
  - Generates a CSV report and a TXT file with filtered URLs.
  - Emails the reports to managers (Cc to department head).

The tool logs its progress, handles errors gracefully, and always
sends an email (even if no new items are found).

REQUIREMENTS
------------
- Python 3.8 or higher
- A working `sendmail` installed and configured on the system.

INSTALLATION
------------
1. Place all Python files (main.py, config.py, models.py, parser.py,
   locator.py, comparator.py, filter.py, reports.py, mail.py,)
   in the same directory.
2. Create a configuration file (see below).
3. Ensure the user running the script has read access to backup
   directory and write access to the output directory.

CONFIGURATION (config.json)
---------------------------
Create a json file with the following structure:

{
  "backup_directory": "/srv/backups",
  "output_directory": "/srv/reports",
  "search_days_back": 7,
  "sendmail_path": "/usr/sbin/sendmail",
  "email": {
    "from": "system@example.com",
    "to": [
      "manager1@example.com",
      "manager2@example.com"
    ],
    "cc": [
      "head@example.com"
    ]
  },
  "logging": {
    "level": "INFO"
  }
}

- `search_days_back`: how many days to look backward if the exact
  target day (27th or 28th) is missing.

RUNNING THE SCRIPT
------------------
Manual execution:
  python3 main.py

Automated monthly run (cron):
  0 3 28 * * /usr/bin/python3 /path/to/main.py >> /var/log/backup_diff.log 2>&1

OUTPUT FILES
------------
Reports are saved under `output_directory/reports_YYYY-MM/`:
- resources_report_YYYY-MM-DD.csv
- resources_urls_YYYY-MM-DD.txt

EMAIL NOTIFICATIONS
-------------------
Subject: Monthly Block List Report - YYYY-MM-DD
Attachments: CSV (all new resources) and TXT (URLs needing review).
If no new resources are found, the email is sent without attachments
but with an informative body.

ERROR HANDLING
--------------
- Missing configuration or backup files → logs error and exits with
  non‑zero code.
- Parse errors → logged and skipped (if possible) or aborts.
- `sendmail` failures → raises an exception and logs the error.

All errors are logged to stdout (which can be redirected by cron).

FILE NAMING CONVENTIONS
-----------------------
Backup files must follow the pattern:
  backup_YYYY-MM-DDTHH_MM_SS.xml

Example: backup_2026-08-28T23_58_00.xml

The script extracts the ISO‑8601 timestamp from the filename.

MODULES OVERVIEW
----------------
- main.py          – orchestrates the entire workflow
- config.py        – loads YAML configuration
- models.py        – defines the Resource dataclass
- parser.py        – parses XML into Resource objects
- locator.py       – finds backup files by date with fallback
- comparator.py    – computes set difference of resources
- filter.py        – decides which URLs need manual review
- reports.py       – generates CSV and TXT reports
- mail.py          – builds and sends email via sendmail

All functions and classes are documented with Google‑style docstrings.

TROUBLESHOOTING
---------------
- If the script cannot find backups, verify the `backup_directory`
  and file naming pattern.
- If the email does not arrive, check the system MTA logs
  (e.g., /var/log/mail.log) and ensure the `from` address is allowed
  by the MTA.

AUTHOR
------
Designed for production use on Linux systems with a local MTA.
For questions or modifications, refer to the inline code documentation.