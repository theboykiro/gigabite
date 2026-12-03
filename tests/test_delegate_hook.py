"""Tests for `gigabite hook delegate` (gigabite/hooks.py): the PreToolUse hook that blocks
the third exploring call in a row once, so the router's delegation rule is a mechanism.

  A. the third consecutive Grep/Glob/Read is blocked (exit 2), the first two proceed;
  B. after a block the count restarts, so a retry proceeds;
  C. an Agent spawn or an Edit/Write ends the streak;
  D. a subagent's own calls are never counted;
  E. sessions are counted apart, and a streak left alone past the TTL is over;
  F. anything unreadable proceeds.
"""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # see tests/_harness.py
import _harness  # noqa: F401,E402  redirects every store into a temp dir

from gigabite import hooks  # noqa: E402


def ev(tool, sid="s1", **extra):
    return json.dumps(dict(session_id=sid, tool_name=tool, tool_input={}, **extra))


class DelegateHook(unittest.TestCase):
    def setUp(self):
        f = hooks._streaks_file()
        if f.exists():
            f.unlink()
        self.t = 1000.0

    def call(self, tool, **kw):
        self.t += 1
        return hooks.delegate(ev(tool, **kw), now=self.t)[0]

    def test_third_sweep_call_is_blocked_first_two_proceed(self):
        self.assertEqual([0, 0, 2], [self.call(t) for t in ("Grep", "Read", "Glob")])

    def test_count_restarts_after_a_block(self):
        for t in ("Grep", "Grep", "Grep"):
            self.call(t)
        self.assertEqual([0, 0, 2], [self.call("Read") for _ in range(3)])

    def test_block_message_says_to_delegate(self):
        for t in ("Grep", "Grep"):
            self.call(t)
        code, err = hooks.delegate(ev("Grep"), now=self.t + 1)
        self.assertEqual(2, code)
        self.assertTrue(err.startswith("gigabite: this sweep should be delegated"))

    def test_spawn_and_edit_end_the_streak(self):
        for end in ("Agent", "Task", "Edit", "Write"):
            self.call("Grep"); self.call("Read")
            self.call(end)
            self.assertEqual(0, self.call("Grep"), end)
            self.call("Agent")  # clean slate

    def test_subagent_calls_are_never_counted(self):
        for _ in range(6):
            self.assertEqual(0, self.call("Grep", agent_id="a1"))
        self.assertEqual(0, self.call("Grep", agent_type="Explore"))

    def test_sessions_are_counted_apart(self):
        self.call("Grep", sid="a"); self.call("Grep", sid="a")
        self.assertEqual(0, self.call("Grep", sid="b"))

    def test_a_stale_streak_is_over(self):
        self.call("Grep"); self.call("Grep")
        self.t += hooks.STREAK_TTL + 1
        self.assertEqual(0, self.call("Grep"))

    def test_unreadable_input_proceeds(self):
        for bad in ("", "not json", "[]", ev("Bash"), json.dumps({"tool_name": "Grep"})):
            self.assertEqual(0, hooks.delegate(bad)[0], bad)

    def test_run_dispatches_the_name(self):
        self.assertIn("delegate", hooks.NAMES)


if __name__ == "__main__":
    unittest.main()
