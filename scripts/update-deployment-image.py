"""Record an immutable image in a Kustomize overlay without changing other images."""
import os
import re
import sys
from pathlib import Path

path = Path(sys.argv[1])
name, tag, digest = (os.environ[key] for key in ("IMAGE_NAME", "IMAGE_TAG", "IMAGE_DIGEST"))
if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
    raise SystemExit("Invalid image digest")
pattern = (rf"(?m)^(?P<indent>[ \t]*)newName:[ \t]*{re.escape(name)}[ \t]*\n"
           r"(?P=indent)newTag:[^\n]*(?:\n(?P=indent)digest:[^\n]*)?")


def replace(match):
    indent = match["indent"]
    return f'{indent}newName: {name}\n{indent}newTag: "{tag}"\n{indent}digest: "{digest}"'


updated, count = re.subn(pattern, replace, path.read_text(encoding="utf-8"))
if count != 1:
    raise SystemExit(f"Expected exactly one image entry for {name}")
path.write_text(updated, encoding="utf-8")
