from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Resource:
    """A single network resource as parsed from a backup.

    All fields are compared in equality and hashing automatically by dataclasses.
    """
    id: str
    dns: str
    url: str
    ip: str
    port: str
