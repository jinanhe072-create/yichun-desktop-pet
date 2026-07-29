import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import ACTIONS, AUDIO_DIR, WINDOW_W, audio_duration_ms, hotspot_action_index


class DesktopPetLogicTests(unittest.TestCase):
    def test_six_actions_are_configured(self):
        self.assertEqual(len(ACTIONS), 6)
        self.assertEqual(ACTIONS[0][1], "区区三万天")
        self.assertEqual(ACTIONS[1][1], "试试又能怎")

    def test_head_alternates_first_two_actions(self):
        self.assertEqual(hotspot_action_index(160, 100, 0), 0)
        self.assertEqual(hotspot_action_index(160, 100, 1), 1)

    def test_hands_map_left_and_right(self):
        self.assertEqual(hotspot_action_index(80, 220), 2)
        self.assertEqual(hotspot_action_index(WINDOW_W - 80, 220), 3)

    def test_lower_body_maps_left_and_right(self):
        self.assertEqual(hotspot_action_index(80, 340), 4)
        self.assertEqual(hotspot_action_index(WINDOW_W - 80, 340), 5)

    def test_missing_audio_uses_safe_fallback(self):
        self.assertEqual(audio_duration_ms(Path("missing.wav")), 2200)

    def test_optional_audio_set_is_complete_when_present(self):
        present = [(AUDIO_DIR / action[2]).exists() for action in ACTIONS]
        if not any(present):
            self.skipTest("public checkout intentionally has no copyrighted audio")
        self.assertTrue(all(present), "optional audio must contain all six clips")
        self.assertTrue(all(audio_duration_ms(AUDIO_DIR / action[2]) >= 600 for action in ACTIONS))


if __name__ == "__main__":
    unittest.main()
