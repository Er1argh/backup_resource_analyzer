import csv
from pathlib import Path
from typing import Optional

from filter import requires_manual_review


class ReportWriter:
    """Generate CSV and TXT reports for manual-review resources."""

    def __init__(self, output_dir: Path, prefix: str):
        """
        Args:
            output_dir: Directory to save output.
            prefix: Prefix for output filenames (e.g. 'manual_review').
        """
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.prefix = prefix

    def generate_csv(self, resources: list, delimiter: str = ",") -> Path:
        """Write a CSV report of resources with header."""
        csv_path = self.output_dir / f"{self.prefix}_report.csv"

        with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
            f.write(f"sep={delimiter}\r\n")
            writer = csv.DictWriter(f, fieldnames=["id", "dns", "url", "ip", "port"], delimiter=delimiter)
            writer.writeheader()

            for r in resources:
                writer.writerow({"id": r.id, "dns": r.dns, "url": r.url, "ip": r.ip, "port": r.port})

        return csv_path

    def generate_manual_review_txt(self, resources: list) -> Optional[Path]:
        urls = [r.url for r in resources if requires_manual_review(url=r.url, dns=r.dns)]

        if not urls:
            return None

        txt_path = self.output_dir / f"{self.prefix}_urls.txt"

        with txt_path.open("w", encoding="utf-8") as f:
            f.write("\n".join(urls) + "\n")

        return txt_path
