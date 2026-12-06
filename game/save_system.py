"""
He thong luu & tai tien trinh cho ALIEN HUNTER - ABANDONED SPACE STATION:
- Luu ban do da mo khoa (1..3), cac ban do da hoan thanh
- Luu danh sach phi hanh doan da giai cuu de dong hanh o cac man tiep theo
- Luu kho vat pham nhiem vu, tong so quai da diet & tong so vat pham da quet AI
(Da xoa hoan toan EXP, Level, Boss, Ky nang).
"""

import json
import os

from game.items_data import CREW_ORDER, MISSION_ITEM_ORDER

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAVE_FILE_PATH = os.path.join(BASE_DIR, "save_game.json")


def save_progress(state, filepath=SAVE_FILE_PATH):
    data = {
        "schema": "abandoned_space_station_v1",
        "unlocked_map": max(1, min(3, int(state.unlocked_map))),
        "completed_maps": sorted(int(m) for m in state.completed_maps if int(m) in (1, 2, 3)),
        "rescued_crew": [c for c in CREW_ORDER if c in state.rescued_crew],
        "inventory": {k: max(0, int(state.inventory.get(k, 0))) for k in MISSION_ITEM_ORDER},
        "total_kills": max(0, int(state.total_kills)),
        "total_scanned_items": max(0, int(state.total_scanned_items)),
        "has_seen_intro_story": bool(state.has_seen_intro_story),
        "low_fx_mode": bool(state.low_fx_mode),
    }
    try:
        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
        return True
    except OSError:
        return False


def load_progress(state, filepath=SAVE_FILE_PATH):
    if not os.path.exists(filepath):
        return False
    try:
        with open(filepath, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if data.get("schema") != "abandoned_space_station_v1":
            # File save cu (co EXP/Level/Boss) -> khoi tao sach cho phien ban Tram Khong Gian
            return False

        completed = {int(m) for m in data.get("completed_maps", []) if int(m) in (1, 2, 3)}
        unlocked = max(1, min(3, int(data.get("unlocked_map", 1))))
        if 1 in completed:
            unlocked = max(unlocked, 2)
        if 2 in completed:
            unlocked = max(unlocked, 3)

        state.unlocked_map = unlocked
        state.completed_maps = completed
        state.rescued_crew = {c for c in data.get("rescued_crew", []) if c in CREW_ORDER}
        inv = data.get("inventory", {})
        for k in MISSION_ITEM_ORDER:
            state.inventory[k] = max(0, int(inv.get(k, 0)))
        state.total_kills = max(0, int(data.get("total_kills", 0)))
        state.total_scanned_items = max(0, int(data.get("total_scanned_items", 0)))
        state.has_seen_intro_story = bool(data.get("has_seen_intro_story", False))
        state.low_fx_mode = bool(data.get("low_fx_mode", False))
        if hasattr(state, "effects"):
            state.effects.low_fx_mode = state.low_fx_mode
        return True
    except (OSError, ValueError, TypeError):
        return False
