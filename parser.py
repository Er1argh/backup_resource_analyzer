import xml.etree.ElementTree as ET
from pathlib import Path
from models import Resource


def parse_xml_file(path: Path) -> list[Resource]:
    """Parse an XML backup file into a list of Resources.

    Each <resource> element is converted to a Resource object with fields (id, dns, url, ip, port).
    Raises RuntimeError if the file cannot be found or parsed.
    """
    try:
        tree = ET.parse(path)
    except (FileNotFoundError, ET.ParseError) as exc:
        raise RuntimeError(f"Failed to parse '{path}': {exc}") from exc

    root = tree.getroot()
    resources = []

    for elem in root.findall("resource"):
        resources.append(Resource(
            id=elem.get("id", ""),
            dns=elem.findtext("dns", ""),
            url=elem.findtext("url", ""),
            ip=elem.findtext("ip", ""),
            port=elem.findtext("port", "")
        ))

    return resources
