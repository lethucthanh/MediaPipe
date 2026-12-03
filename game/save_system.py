import json
import os


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAVE_FILE_PATH = os.path.join(BASE_DIR, "save_game.json")


def save_progress(state, filepath=SAVE_FILE_PATH):
    """
    Luu tien trinh lau dai vao save_game.json:
    - Cap do, EXP, mau toi da, man da mo khoa, diem, lich su nang cap da chon.
    - KHONG luu cac buff tam thoi co thoi gian dem nguoc.
    """
    data = {
        "level": int(state.level),
        "xp": int(state.xp),
        "xp_to_next": int(state.xp_to_next),
        "player_max_hp": int(state.player_max_hp),
        "unlocked_stage": int(state.unlocked_stage),
        "score": int(state.score),
        "chosen_upgrades": dict(state.chosen_upgrades),
        "has_seen_intro_story": bool(getattr(state, "has_seen_intro_story", False)),
    }
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except OSError:
        return False


def load_progress(state, filepath=SAVE_FILE_PATH):
    """Tai tien trinh da luu tu save_game.json neu ton tai."""
    if not os.path.exists(filepath):
        return False
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError, TypeError):
        return False

    state.level = max(1, int(data.get("level", 1)))
    state.xp_to_next = 100 + (state.level - 1) * 50
    state.xp = max(0, min(state.xp_to_next - 1, int(data.get("xp", 0))))
    state.player_max_hp = max(100, min(300, int(data.get("player_max_hp", 100))))
    state.player_hp = state.player_max_hp
    state.unlocked_stage = 3
    state.score = max(0, int(data.get("score", 0)))

    saved_upgrades = data.get("chosen_upgrades", {})
    if isinstance(saved_upgrades, dict):
        state.chosen_upgrades = {
            str(k): int(v) for k, v in saved_upgrades.items() if isinstance(v, (int, float))
        }
    state.has_seen_intro_story = bool(data.get("has_seen_intro_story", False))
    return True
