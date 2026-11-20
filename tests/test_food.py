"""Tests for food.py — placement avoids the snake; None when full."""

from food import Food


def test_respawn_avoids_occupied_cells():
    food = Food(10, 10)
    occupied = [(x, 5) for x in range(10)]  # a full row is taken
    for _ in range(20):
        food.respawn(occupied)
        assert food.position is not None
        assert food.position not in occupied


def test_respawn_returns_none_when_board_is_full():
    food = Food(2, 2)
    occupied = [(x, y) for x in range(2) for y in range(2)]
    assert food.respawn(occupied) is None
    assert food.position is None


def test_respawn_uses_the_last_free_cell():
    food = Food(2, 2)
    occupied = [(0, 0), (1, 0), (0, 1)]
    assert food.respawn(occupied) == (1, 1)
