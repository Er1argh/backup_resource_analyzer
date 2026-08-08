import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from parser import parse_xml_file


class BackupLocator:
    """Find backup files by date in a directory, with fallback searching."""

    def __init__(self, backup_dir: Path, pattern: str = "backup_*.xml"):
        self.backup_dir = backup_dir
        self.pattern = pattern

    @staticmethod
    def _extract_date(path: Path) -> Optional[datetime]:
        """Extract a datetime from filename using regex (ISO format)."""
        match = re.search(r"(\d{4}-\d{2}-\d{2}T\d{1,2}_\d{1,2}_\d{1,2})", path.name)

        if not match:
            return None

        raw = match.group(1)
        date_part, time_part = raw.split('T')
        h, m, s = time_part.split('_')
        h = h.zfill(2)
        m = m.zfill(2)
        s = s.zfill(2)
        normalized = f"{date_part}T{h}_{m}_{s}"

        return datetime.strptime(normalized, "%Y-%m-%dT%H_%M_%S")

    def find_by_date(self, target_date: datetime, max_days_back: int = 7) -> tuple[Path, list] | tuple[None, None]:
        """Find a backup on or before target_date (searching up to max_days_back days).

        Returns (file_path, resources_list). Returns (None, None) if not found.
        """
        candidates = []

        for file in self.backup_dir.glob(self.pattern):
            try:
                dt = self._extract_date(file)
                if dt:
                    candidates.append((dt, file))
            except (ValueError, re.error):
                continue

        for offset in range(max_days_back + 1):
            day = (target_date - timedelta(days=offset)).date()
            same_day = [(dt, file) for dt, file in candidates if dt.date() == day]

            if same_day:
                file = max(same_day, key=lambda x: x[0])[1]
                resources = parse_xml_file(file)
                return file, resources

        return None, None
