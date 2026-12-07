import pytest

import grid_rpg_ai.data.objectives as objectives
from grid_rpg_ai.gamestate import GameState, MoveResult

state = GameState(
    rows=6,
    cols=6,
    player_pos=(2, 2),
    goal_pos=(5, 5),
)

print("INITIAL")
print("player_pos:", state.player_pos)
print("turn:", state.turn)
print("inventory:", state.inventory)
print("status:", state.status)
print("log:", state.log)
print()

dummy_result = MoveResult(
    intended_direction="right",
    attempted_pos=(2, 3),
    final_pos=(2, 3),
    success=True,
    turn_spent=True,
    event_type="reward",
    event_text="You step onto a dusty tile and find a rusty key.",
    reward={"rusty_key": 1},
    status_updates={"saw_strange_marks": True},
)

state.apply_move_result(dummy_result)

print("AFTER APPLY")
print("player_pos:", state.player_pos)
print("turn:", state.turn)
print("inventory:", state.inventory)
print("status:", state.status)
print("log:", state.log)
print("victory:", state.is_victory())


def test_objective_survives_serialization_and_legacy_state_loads():
    original = GameState(2, 2, (0, 0), (1, 1), objective_id="tower")
    saved = original.to_dict()

    assert GameState.from_dict(saved).objective_id == "tower"
    del saved["objective_id"]
    assert GameState.from_dict(saved).objective_id is None


def test_reset_selects_a_new_objective_without_changing_victory_rules(monkeypatch):
    monkeypatch.setattr(objectives, "choice", lambda options: options[-1])
    game = GameState(2, 2, (0, 0), (1, 1), objective_id="tower")

    game.reset((0, 0), (1, 1))

    assert game.objective_id == "relic"
    assert not game.is_victory()
    game.player_pos = (1, 1)
    assert game.is_victory()


def test_unknown_objective_is_reported():
    with pytest.raises(ValueError, match="Unknown objective"):
        objectives.objective_description("missing", "en")