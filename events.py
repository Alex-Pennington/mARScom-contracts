"""Validate one offline delivery event per line on stdin."""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

V = Path(__file__).resolve().parent / "v1"


def event_validator():
    schema = json.loads((V / "event.schema.json").read_text())
    registry = json.loads((V / "registry.json").read_text())
    schema["properties"]["module"]["enum"] = list(registry["modules"])
    schema["properties"]["mode"]["enum"] = [None, *registry["modes"]]
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


if __name__ == "__main__":
    validator = event_validator()
    for number, line in enumerate(sys.stdin, 1):
        try:
            event = json.loads(line)
        except ValueError:
            sys.exit(f"Invalid JSON at line {number}")
        if not validator.is_valid(event):
            sys.exit(f"Invalid delivery event at line {number}")
