"""Tests for the explicit source-linked question mapping."""
from __future__ import annotations

import unittest

from kordi import build_kb, question_map


class QuestionMapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = build_kb.read_source()
        cls.kb = build_kb.build(cls.raw)
        cls.mapping = question_map.build_question_map(cls.kb)

    def test_one_mapping_per_populated_topic_category(self):
        expected = {
            (topic, entry["category"])
            for topic, entries in self.kb["topics"].items()
            for entry in entries
        }
        actual = {
            (item["topic"], item["category"])
            for item in self.mapping["questions"]
        }
        self.assertEqual(actual, expected)

    def test_every_target_resolves_to_exact_entry_and_source(self):
        self.assertEqual(
            question_map.verify_question_map(self.mapping, self.kb),
            self.kb["meta"]["entries"],
        )

    def test_questions_and_triggers_are_not_empty(self):
        for item in self.mapping["questions"]:
            self.assertTrue(item["possible_question"])
            self.assertTrue(item["trigger_words"])
            self.assertTrue(item["keywords"])
            self.assertTrue(item["target_entry_ids"])

    def test_no_duplicate_question_ids(self):
        ids = [item["question_id"] for item in self.mapping["questions"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_source_passages_are_not_rewritten(self):
        self.assertEqual(build_kb.verify(self.kb, self.raw), 4192)


if __name__ == "__main__":
    unittest.main()
