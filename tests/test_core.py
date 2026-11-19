import unittest

from confusable_homoglyph import (
    CONFUSABLES,
    CONFUSABLE_TARGETS,
    ConfusableMatch,
    find_confusables,
    is_confusable,
    skeleton,
)


class IsConfusableTests(unittest.TestCase):
    def test_ascii_letter_is_not_confusable(self):
        self.assertFalse(is_confusable("a"))
        self.assertFalse(is_confusable("Z"))

    def test_ascii_digit_is_not_confusable(self):
        self.assertFalse(is_confusable("0"))
        self.assertFalse(is_confusable("9"))

    def test_cyrillic_a_is_confusable(self):
        # U+0430 CYRILLIC SMALL LETTER A looks like Latin 'a'.
        self.assertTrue(is_confusable("\u0430"))

    def test_fullwidth_digit_is_confusable(self):
        self.assertTrue(is_confusable("\uff11"))  # １

    def test_empty_string_is_not_confusable(self):
        self.assertFalse(is_confusable(""))

    def test_multi_character_string_is_not_confusable(self):
        # The function is defined over single code points only.
        self.assertFalse(is_confusable("ab"))
        self.assertFalse(is_confusable("\u0430\u0435"))

    def test_non_string_is_not_confusable(self):
        self.assertFalse(is_confusable(None))
        self.assertFalse(is_confusable(65))


class FindConfusablesTests(unittest.TestCase):
    def test_plain_ascii_has_no_matches(self):
        self.assertEqual(find_confusables("hello world 123"), [])

    def test_finds_single_match_with_index_and_target(self):
        text = "p\u0430ypal"  # 'p', Cyrillic a, 'y', 'p', 'a', 'l'
        matches = find_confusables(text)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0], ConfusableMatch(1, "\u0430", "a"))

    def test_preserves_source_order_and_duplicates(self):
        text = "\u0430\u0430"  # two Cyrillic a's
        matches = find_confusables(text)
        self.assertEqual(
            matches,
            [ConfusableMatch(0, "\u0430", "a"), ConfusableMatch(1, "\u0430", "a")],
        )

    def test_indices_are_code_point_offsets(self):
        # A non-BMP mathematical letter must count as one code point.
        text = "a\U0001d400b"
        matches = find_confusables(text)
        self.assertEqual(matches, [ConfusableMatch(1, "\U0001d400", "A")])

    def test_empty_string_returns_empty_list(self):
        self.assertEqual(find_confusables(""), [])

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            find_confusables(b"\x00")

    def test_mixed_lookalikes(self):
        text = "\u0430\u0412\uff11"  # Cyrillic a, Cyrillic Ve, fullwidth one
        matches = find_confusables(text)
        self.assertEqual(
            matches,
            [
                ConfusableMatch(0, "\u0430", "a"),
                ConfusableMatch(1, "\u0412", "B"),
                ConfusableMatch(2, "\uff11", "1"),
            ],
        )


class SkeletonTests(unittest.TestCase):
    def test_ascii_passes_through_unchanged(self):
        self.assertEqual(skeleton("hello"), "hello")

    def test_confusables_are_replaced(self):
        self.assertEqual(skeleton("\u0430\u0435\u043e"), "aeo")

    def test_mixed_string(self):
        self.assertEqual(skeleton("p\u0430ypal"), "paypal")

    def test_non_confusable_non_ascii_is_kept(self):
        # U+4E2D is not in the table and must not be dropped or altered.
        self.assertEqual(skeleton("\u4e2d"), "\u4e2d")

    def test_empty_string(self):
        self.assertEqual(skeleton(""), "")

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            skeleton(None)


class TableIntegrityTests(unittest.TestCase):
    def test_all_keys_are_single_characters(self):
        for key in CONFUSABLES:
            self.assertEqual(len(key), 1, msg=repr(key))

    def test_all_targets_are_ascii(self):
        for value in CONFUSABLES.values():
            self.assertTrue(value.isascii(), msg=repr(value))
            self.assertEqual(len(value), 1, msg=repr(value))

    def test_confusable_targets_matches_values(self):
        self.assertEqual(CONFUSABLE_TARGETS, frozenset(CONFUSABLES.values()))

    def test_lookup_is_consistent_with_is_confusable(self):
        for char in CONFUSABLES:
            self.assertTrue(is_confusable(char))
            self.assertIn(char, CONFUSABLES)


if __name__ == "__main__":
    unittest.main()
