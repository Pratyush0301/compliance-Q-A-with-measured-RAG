"""Download the four acts as XHTML from the Publications Office of the EU into data/raw.

Existing files are kept; delete one to fetch it again.
"""

import requests

from crag.config import load_config, resolve

cfg = load_config()
raw = resolve(cfg["paths"]["raw"])
raw.mkdir(parents=True, exist_ok=True)
for name, act in cfg["acts"].items():
    path = raw / f"{act['celex']}.xhtml"
    if path.exists():
        print(f"{name}: {path.name} already there")
        continue
    r = requests.get(
        cfg["source"] + str(act["celex"]),
        headers={"Accept": "application/xhtml+xml", "Accept-Language": "eng"},
        timeout=120,
    )
    r.raise_for_status()
    path.write_bytes(r.content)
    print(f"{name}: {path.name}, {len(r.content):,} bytes")
