import json
from pathlib import Path
from typing import Dict, Any


class Config:
    """Application configuration loaded from a JSON file.

    Attributes:
        backup_directory (Path): Directory where backup XML files are stored.
        output_directory (Path): Directory where reports will be saved.
        search_days_back (int): Number of days to look back if exact target day is missing.
        sendmail_path (Path): Path to the sendmail executable.
        email (Dict[str, Any]): Email settings containing 'from', 'to', and optionally 'cc'.
        logging_level (str): Logging verbosity level (e.g., 'INFO', 'DEBUG').
    """

    def __init__(self, data: Dict[str, Any]) -> None:
        """Initialize configuration from a dictionary.

        Args:
            data: Dictionary with keys: backup_directory, output_directory,
                  search_days_back, email, logging.
        """
        self.backup_directory = Path(data.get("backup_directory", "/srv/backups"))
        self.output_directory = Path(data.get("output_directory", "/srv/reports"))
        self.search_days_back = int(data.get("search_days_back", 7))
        self.sendmail_path = data.get("sendmail_path", "/usr/sbin/sendmail")
        self.email = data.get("email", {})
        self.logging_level = data.get("logging", {}).get("level", "INFO")


def load_config(config_path: str) -> Config:
    """Load and parse JSON configuration file.

    The expected JSON structure should contain the keys:
    - backup_directory (str)
    - output_directory (str)
    - search_days_back (int)
    - email (dict with 'from', 'to', optional 'cc')
    - logging (dict with 'level')

    Args:
        config_path: Path to the JSON configuration file.

    Returns:
        Config object populated with the loaded settings.

    Raises:
        FileNotFoundError: If the configuration file does not exist.
        json.JSONDecodeError: If the file contains invalid JSON.
    """
    path = Path(config_path)

    if not path.exists():
        raise FileNotFoundError(f"Config not found: {path}")

    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    return Config(data)
