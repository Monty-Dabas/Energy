"""Load the existing, operator-selected RKF representation implementation."""
import hashlib
import json
from pathlib import Path
import sys


def load_representation(root):
    manifest = json.loads(Path(__file__).with_name("rkf_sources.json").read_text())
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("RKF checkout must be a directory")
    for file, digest in manifest["files"].items():
        path = root / file
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("pinned RKF source missing or changed: " + file)
        name = file.removesuffix(".py").replace("/", ".").removesuffix(".__init__")
        if name in sys.modules:
            origin = getattr(sys.modules[name], "__file__", None)
            if origin is None or Path(origin).resolve() != path.resolve():
                raise ValueError("another RKF checkout is already loaded")
    sys.path.insert(0, str(root))
    try:
        from applications.recognition_unified import representation
    finally:
        sys.path.pop(0)
    return manifest["revision"], representation
