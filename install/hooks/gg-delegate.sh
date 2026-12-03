#!/usr/bin/env bash
# gigabite PreToolUse hook — the third exploring call in a row is blocked once.
# The router block says to delegate a sweep on the third search or read in a row; as
# prose that was ignored, so this blocks that call once and says so (gigabite/hooks.py).
#
# The work is `gigabite hook delegate`, which runs the same on macOS and Windows;
# this wrapper keeps the path an install already registered.
# Contract with Claude Code (PreToolUse, matcher Grep|Glob|Read|Edit|Write|...|Agent|Task):
#   · exit 2 + stderr → the call is blocked and stderr goes back to Claude to retry
#   · exit 0          → the call proceeds
# Anything else the launcher does (gone, crashed, or an older gigabite that has no
# `hook` and exits 2 from argparse) proceeds: a bug here must never wedge a session.

GIGABITE_BIN="__GIGABITE_BIN__"

[ -t 0 ] && exit 0

err=$("$GIGABITE_BIN" hook delegate 2>&1 >/dev/null)
rc=$?
case "$err" in
  "gigabite: this sweep should be delegated"*) ;;
  *) exit 0 ;;
esac
[ "$rc" -eq 2 ] || exit 0
printf '%s\n' "$err" >&2
exit 2
