from __future__ import annotations

import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = (ROOT / "PvZVSBot.py").read_text(encoding="utf-8")
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))

ast.parse(SOURCE)

assert 'VERSION = "0.1.0"' in SOURCE or "VERSION = '0.1.0'" in SOURCE
assert CONFIG["game"]["process_name"] == "Replanted.exe"
assert CONFIG["game"]["plant_col_max"] == 5
assert CONFIG["game"]["zombie_col_min"] == 6
assert CONFIG["game"]["zombie_col_max"] == 8

strategy = CONFIG["bot"]["strategy"]
assert strategy["minimum_sunflowers"] == 3
assert strategy["grave_priority_columns"] == [8, 7, 6]
assert strategy["threat_hold_seconds"] == 13.0

sun = CONFIG["bot"]["sun_collection"]
assert sun["only_on_plant_side"] is False
assert sun["minimum_interval_seconds"] == 3.0
assert sun["maximum_interval_seconds"] == 5.0

for feature in [
    "class SpaceAutoCollector",
    "user32.SendInput",
    "def reinforce_lane_threats",
    "def sync_grave_map",
    "self.minimum_sunflowers",
    "Graves first: complete column 9, then 8 and 7, then attack.",
]:
    assert feature in SOURCE, feature

assert not re.search(r"[\u0400-\u04FF]", SOURCE)

print("SELF TEST PASSED")
print("- Version: 0.1.0")
print("- English-only UI")
print("- Minimum three Sunflowers")
print("- Grave priority: columns 9, 8, 7")
print("- Space auto-collection for both sides")
print("- Threat-memory defense enabled")
