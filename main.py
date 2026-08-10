import sys
import logging
from datetime import datetime, timedelta
from pathlib import Path

from filter import requires_manual_review
from locator import BackupLocator
from comparator import ResourceComparator
from reports import ReportWriter
from mail import MailSender
import config

script_dir = Path(__file__).parent
config_path = script_dir / "config.json"
cfg = config.load_config(str(config_path))

logging.basicConfig(level=cfg.logging_level, format="%(levelname)s: %(message)s")


def safe_date(year: int, month: int, day: int) -> datetime:
    """Clamp a day to the last day of month if needed."""
    if month == 12:
        next_month = datetime(year + 1, 1, 1)
    else:
        next_month = datetime(year, month + 1, 1)

    last_day = (next_month - timedelta(days=1)).day
    day = min(day, last_day)

    return datetime(year, month, day, 0, 0, 0)


def main():
    today = datetime.now()

    # Compute target dates
    last_month = (today.replace(day=1) - timedelta(days=1))
    prev_date = safe_date(last_month.year, last_month.month, 27)
    curr_date = safe_date(today.year, today.month, 28)

    logging.info("Looking for previous backup on %s", prev_date.date())
    logging.info("Looking for current backup on %s", curr_date.date())

    locator = BackupLocator(Path(cfg.backup_directory))
    old_file, old_resources = locator.find_by_date(prev_date, cfg.search_days_back)
    new_file, new_resources = locator.find_by_date(curr_date, cfg.search_days_back)

    if not old_file or not new_file:
        logging.error("Required backup not found.")
        return 1

    logging.info("Old backup: %s (%d resources)", old_file.name, len(old_resources))
    logging.info("New backup: %s (%d resources)", new_file.name, len(new_resources))

    # Compute differences
    added = ResourceComparator.diff(new_resources, old_resources)
    logging.info("New resources: %d", len(added))

    manual_resources = [r for r in added if requires_manual_review(url=r.url, dns=r.dns)]
    logging.info("Resources needing manual review: %d", len(manual_resources))

    # Prepare outputs
    out_dir = Path(cfg.output_directory) / f"reports_{curr_date.strftime('%Y-%m')}"
    writer = ReportWriter(out_dir, prefix="resources")
    attachments = []

    if manual_resources:
        csv_path = writer.generate_csv(manual_resources, delimiter=",")
        attachments.append(csv_path)
        txt_path = writer.generate_manual_review_txt(manual_resources)

        if txt_path:
            attachments.append(txt_path)

    # Compose email
    sender = cfg.email['from']
    to_list = cfg.email['to']
    cc_list = cfg.email.get('cc', [])
    subject = f"Monthly Block List Report - {curr_date.strftime('%Y-%m-%d')}"

    if added:
        body = (f"Backups compared:\n"
                f" - Previous: {old_file.name}\n"
                f" - Current : {new_file.name}\n\n"
                f"Found {len(added)} new resource(s). Please see attached report and URLs.")
    else:
        body = (f"Backups compared:\n"
                f" - Previous: {old_file.name}\n"
                f" - Current : {new_file.name}\n\n"
                "No new resources were found this month.")

    mailer = MailSender(sendmail_path=cfg.sendmail_path)
    mailer.send_email(sender, to_list, cc_list, subject, body, attachments)

    logging.info("Email sent successfully.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
