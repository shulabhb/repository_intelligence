import json
import sys

from . import api


def main() -> int:
    api.create_item("demo-1", "Demo widget", 3)
    json.dump(api.list_items(), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
