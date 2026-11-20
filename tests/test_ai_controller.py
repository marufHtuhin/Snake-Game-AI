"""Tests for ai/ai_controller.py — food seeking, fallback, caching, simulation."""

import random
from collections import deque

from snake import Snake, DIRECTIONS, OPPOSITE
from food import Food
from ai.ai_controller import AIController


def _legal_next_head(snake, direction, food_pos, cols, rows):
    """The cell the snake would enter, and whether it is legal (game rules)."""
    dx, dy = DIRECTIONS[direction]
    nxt = (snake.head[0] + dx, snake.head[1] + dy)
    eating = nxt == food_pos
    body = list(snake.body) if eating else list(snake.body)[:-1]
    return nxt, (0 <= nxt[0] < cols and 0 <= nxt[1] < rows) and nxt not in body


def test_moves_toward_food_on_open_board():
    ai = AIController(12, 10)
    snake = Snake(12, 10)  # head (6, 5), moving RIGHT
    direction = ai.choose_direction(snake, (9, 5))
    assert direction == "RIGHT"
    assert ai.path  # a plan was made and cached


def test_cached_plan_is_reused_on_the_next_move(monkeypatch):
    # Count A* calls: the first decision plans (A* runs), the second one
    # reuses the cached plan, so A* must not run at all — the plan is long
    # (> 2 steps), so no re-validation happens either.
    import ai.ai_controller as ctrl

    calls = []
    real_astar = ctrl.astar

    def counting_astar(*args, **kwargs):
        calls.append(1)
        return real_astar(*args, **kwargs)

    monkeypatch.setattr(ctrl, "astar", counting_astar)

    ai = AIController(12, 10)
    snake = Snake(12, 10)
    food_pos = (11, 5)  # five steps away: a long, cacheable plan
    first = ai.choose_direction(snake, food_pos)
    assert calls, "the first decision should run A*"
    assert ai._plan, "the accepted food path should be cached"
    assert ai._plan_food == food_pos
    plan_len = len(ai._plan)

    # Move the snake one step along the chosen direction, as the game does.
    snake.set_direction(first)
    snake.apply_queue()
    snake.move()
    calls.clear()
    second = ai.choose_direction(snake, food_pos)
    assert second in DIRECTIONS
    assert calls == [], "the second decision must reuse the cache, not A*"
    assert len(ai._plan) == plan_len - 1
    # And the snake is now closer to the food than it was.
    assert abs(snake.head[0] - 11) + abs(snake.head[1] - 5) < 5


def test_no_food_path_returns_a_legal_fallback_move():
    # The food at (3, 3) is ringed by non-tail body cells, so A* has no
    # route; the tail is one step away, so tail-chasing is skipped too.
    # The only legal move from the head is DOWN (toward the tail cell).
    ai = AIController(6, 6)
    snake = Snake(6, 6)
    snake.body = deque([
        (0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2),
        (4, 2), (4, 3), (4, 4), (3, 4), (2, 4), (2, 3),
        (2, 2), (1, 2), (0, 2), (0, 1),
    ])
    snake.direction = "RIGHT"
    direction = ai.choose_direction(snake, (3, 3))
    assert direction == "DOWN"
    nxt, legal = _legal_next_head(snake, direction, (3, 3), 6, 6)
    assert legal


def test_tight_scenario_does_not_crash_and_stays_legal():
    # A long snake on a small board: the AI must always answer with a
    # direction, and it must never be a 180-degree reversal.
    ai = AIController(8, 8)
    snake = Snake(8, 8)
    snake.body = deque([
        (4, 4), (4, 3), (4, 2), (3, 2), (2, 2), (2, 3),
        (2, 4), (3, 4), (3, 5), (2, 5), (1, 5), (1, 4),
    ])
    snake.direction = "RIGHT"
    for food_pos in [(7, 7), (0, 0), (7, 0)]:
        direction = ai.choose_direction(snake, food_pos)
        assert direction in DIRECTIONS
        assert direction != OPPOSITE[snake.direction]


def test_stall_counter_resets_when_food_changes():
    # Regression test for the ordering bug: the stall reset must happen
    # BEFORE the "loose" safety check, so a stale stall count from the
    # previous food can never make the AI accept an unsafe path.
    ai = AIController(12, 10)
    snake = Snake(12, 10)
    ai._food = (1, 1)
    ai.stall = 50  # stale count left over from the previous food
    direction = ai.choose_direction(snake, (9, 5))
    assert direction in DIRECTIONS
    # Fresh food => stall was reset (0), or incremented once at most if
    # this move happened to tail-chase — never the stale 50.
    assert ai.stall <= 1


def test_ai_survives_300_moves_and_eats():
    # End-to-end simulation mirroring game.py's update() rules:
    # the tail vacates its cell unless the snake eats on that move.
    random.seed(0)
    cols, rows = 12, 10
    snake = Snake(cols, rows)
    food = Food(cols, rows)
    food.respawn(snake.body)
    ai = AIController(cols, rows)
    score = 0
    for _ in range(300):
        direction = ai.choose_direction(snake, food.position)
        snake.set_direction(direction)
        snake.apply_queue()
        nxt = snake.next_head()
        eating = nxt == food.position
        collision_body = list(snake.body) if eating else list(snake.body)[:-1]
        hit_wall = not (0 <= nxt[0] < cols and 0 <= nxt[1] < rows)
        assert not hit_wall, f"AI hit the wall at {nxt}"
        assert nxt not in collision_body, f"AI hit itself at {nxt}"
        if eating:
            snake.grow()
        snake.move()
        if eating:
            score += 10
            food.respawn(snake.body)
            assert food.position is not None
    assert score > 0, "the AI should have eaten at least once in 300 moves"
