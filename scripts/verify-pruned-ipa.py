#!/usr/bin/env python3
"""Verify actual packaged components and produce a reproducible size inventory."""
import hashlib
import json
import plistlib
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

ipa = Path(sys.argv[1])
report = Path(sys.argv[2])
with zipfile.ZipFile(ipa) as archive:
    files = [entry for entry in archive.infolist() if not entry.is_dir()]
    names = {entry.filename for entry in files}
    roots = sorted(name for name in names if name.startswith("Payload/") and name.count("/") == 2 and name.endswith(".app/Info.plist"))
    if len(roots) != 1:
        raise SystemExit("Expected a single main iOS app")
    prefix = roots[0].removesuffix("Info.plist")
    main = plistlib.loads(archive.read(roots[0]))
    groups = defaultdict(lambda: {"bytes": 0, "compressed_bytes": 0, "files": 0})
    extensions, frameworks, forbidden = set(), set(), []
    for entry in files:
        if not entry.filename.startswith(prefix):
            continue
        relative = entry.filename[len(prefix):]
        parts = relative.split("/")
        key = "/".join(parts[:2]) if len(parts) > 2 and parts[0] in ("Frameworks", "PlugIns") else parts[0]
        item = groups[key]
        item["bytes"] += entry.file_size
        item["compressed_bytes"] += entry.compress_size
        item["files"] += 1
        if len(parts) > 2 and parts[0] == "PlugIns" and parts[1].endswith(".appex"):
            extensions.add(parts[1])
        if len(parts) > 2 and parts[0] == "Frameworks" and parts[1].endswith(".framework"):
            frameworks.add(parts[1])
        if any("ghostty" in part.lower() for part in parts) or any(part in {"ShareExtension.appex", "ActionExtension.appex"} for part in parts):
            forbidden.append(relative)
    required = ["Extension.appex", "FileProviderExtension.appex"]
    missing = sorted(set(required) - extensions)
    result = {
        "ipa": ipa.name,
        "ipa_bytes": ipa.stat().st_size,
        "sha256": hashlib.file_digest(ipa.open("rb"), "sha256").hexdigest(),
        "bundle_id": main.get("CFBundleIdentifier"),
        "display_name": main.get("CFBundleDisplayName", main.get("CFBundleName")),
        "version": main.get("CFBundleShortVersionString"),
        "build": main.get("CFBundleVersion"),
        "extensions": sorted(extensions),
        "frameworks": sorted(frameworks),
        "components": dict(sorted(groups.items())),
        "forbidden_files": forbidden,
        "missing_required_extensions": missing,
        "passed": not forbidden and not missing,
    }
report.parent.mkdir(parents=True, exist_ok=True)
report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(result, ensure_ascii=False, indent=2))
if not result["passed"]:
    raise SystemExit("IPA pruning inventory verification failed")
