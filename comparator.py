from models import Resource


class ResourceComparator:
    """Compare two lists of resources, returning those in new_resources not in old_resources."""

    @staticmethod
    def diff(new_resources: list[Resource], old_resources: list[Resource]) -> list[Resource]:
        """Return items present in new_resources but not in old_resources (by equality of all fields)."""
        old_set = set(old_resources)
        new_set = set(new_resources)

        return [r for r in new_set if r not in old_set]
