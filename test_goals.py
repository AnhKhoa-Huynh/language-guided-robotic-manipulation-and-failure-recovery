"""Parser regression tests that do not require MuJoCo or model weights."""

import unittest

from goals import examples, rules, test


class TestAllocationTerms(unittest.TestCase):
    def test_benchmark_unchanged(self):
        for instruction, expected in examples + test:
            with self.subTest(instruction=instruction):
                self.assertEqual(rules(instruction), expected)

    def test_nonallocation_words_are_not_targets(self):
        for instruction in (
            "Put infrared north and blueprint south.",
            "Put red northeast and blue southwest.",
            "Put red northbound and blue southbound.",
            "Put red north-east and blue south-west.",
            "Put red north east and blue south west.",
        ):
            with self.subTest(instruction=instruction):
                self.assertEqual(rules(instruction), "C")

    def test_supported_direction_variants(self):
        self.assertEqual(rules("Red on the northern pad, blue on the southern pad."), "A")
        self.assertEqual(rules("BLUE north, RED south."), "B")
