# Copyright (c) 2026 Milkeyyy

import json
from pathlib import Path

from mogutune_core.progression import Action, HostProgression, VoteProgression
from mogutune_core.roster import Roster

GOLDEN = Path(__file__).parent / "golden"


def _roster_with(ids: list[int]) -> Roster:
	roster = Roster()
	for user_id in ids:
		roster.add_player(user_id)
	return roster


def test_vote_thresholds_golden() -> None:
	data = json.loads((GOLDEN / "vote_thresholds.json").read_text(encoding="utf-8"))
	prog = VoteProgression(threshold_ratio=data["threshold_ratio"])
	roster = _roster_with([1, 2, 3, 4])
	for step in data["steps"]:
		action = Action[step["action"]]
		if "vote" in step:
			prog.vote(Action[step["vote"]["action"]], step["vote"]["user"], roster)
		elif "unvote" in step:
			prog.unvote_on_leave(step["unvote"]["user"])
		else:
			prog.reset()
		assert prog.votes(action) == step["expected_votes"]
		assert prog.should_advance(action, data["active_players"]) is step["should_advance"]


def test_vote_rejects_non_participant() -> None:
	prog = VoteProgression(threshold_ratio=0.5)
	roster = _roster_with([1])
	assert prog.vote(Action.NEXT, 99, roster) is False
	assert prog.votes(Action.NEXT) == 0
	assert prog.vote(Action.NEXT, 1, roster) is True
	assert prog.vote(Action.SKIP, 1, roster) is False
	assert prog.votes(Action.NEXT) == 1
	assert prog.votes(Action.SKIP) == 0


def test_host_progression() -> None:
	prog = HostProgression()
	assert prog.can_advance(Action.NEXT, actor_id=1, owner_id=1) is True
	assert prog.can_advance(Action.NEXT, actor_id=2, owner_id=1) is False
