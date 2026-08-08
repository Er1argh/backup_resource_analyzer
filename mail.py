import subprocess
import sys
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from email.utils import formatdate
from pathlib import Path


class MailSender:
    """Compose and send an email with optional attachments via the sendmail command."""

    def __init__(self, sendmail_path: str = "/usr/sbin/sendmail"):
        self.sendmail_path = sendmail_path

        if not Path(sendmail_path).exists():
            raise FileNotFoundError(f"sendmail not found at {sendmail_path}")

    def send_email(self, sender: str, to_list: list[str], cc_list: list[str], subject: str, body: str,
                   attachments: list[Path] = None):
        """Send the email. Raises an exception if sendmail fails."""
        msg = MIMEMultipart()
        msg['From'] = sender
        msg['To'] = ", ".join(to_list)

        if cc_list:
            msg['Cc'] = ", ".join(cc_list)

        msg['Date'] = formatdate(localtime=True)
        msg['Subject'] = subject
        msg.attach(MIMEText(body, "plain"))

        for path in attachments or []:
            with open(path, "rb") as f:
                part = MIMEApplication(f.read(), Name=path.name)

            part['Content-Disposition'] = f'attachment; filename="{path.name}"'
            msg.attach(part)

        p = subprocess.Popen([self.sendmail_path, "-t", "-oi"], stdin=subprocess.PIPE)
        p.communicate(input=msg.as_bytes() if sys.version_info >= (3, 0) else msg.as_string().encode())

        if p.returncode != 0:
            raise RuntimeError(f"sendmail exited with {p.returncode}")
