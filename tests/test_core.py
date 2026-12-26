"""Unit tests for BestBrain core logic (no network, no server)."""
from __future__ import annotations

import unittest
from types import SimpleNamespace
from unittest.mock import patch

import orchestrator
from dev_ai import DevAI
from millionaire import ask_question


class TestDevAI(unittest.TestCase):
    def test_generate_returns_instruction(self):
        out = DevAI().generate("teach me python")
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["instruction"], "teach me python")
        self.assertIn("message", out)


class TestMillionaire(unittest.TestCase):
    def test_question_shape(self):
        q = ask_question()
        self.assertIn("question", q)
        self.assertEqual(len(q["options"]), 4)
        self.assertEqual(q["options"][q["answer"]], "Guido van Rossum")


class TestBestBrain(unittest.TestCase):
    def test_fallback_message(self):
        brain = orchestrator.BestBrain()
        self.assertIn("hello", brain.fallback("hello"))

    def test_process_uses_network_reply_when_available(self):
        brain = orchestrator.BestBrain()
        reply = SimpleNamespace(
            json=lambda: {"choices": [{"message": {"content": "network answer"}}]}
        )
        with patch.object(orchestrator.requests, "post", return_value=reply):
            self.assertEqual(brain.process("hi"), "network answer")

    def test_process_falls_back_on_network_error(self):
        brain = orchestrator.BestBrain()
        with patch.object(
            orchestrator.requests, "post", side_effect=RuntimeError("offline")
        ):
            self.assertIn("fallback mode", brain.process("hi"))

    def test_process_falls_back_on_malformed_reply(self):
        brain = orchestrator.BestBrain()
        reply = SimpleNamespace(json=lambda: {})
        with patch.object(orchestrator.requests, "post", return_value=reply):
            self.assertIn("fallback mode", brain.process("hi"))
