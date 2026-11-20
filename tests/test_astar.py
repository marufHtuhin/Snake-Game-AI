"""Tests for ai/astar.py — shortest paths, blocked goals, edge cases."""

from ai.astar import astar, heuristic


def test_open_grid_path_length_is_manhattan_distance():
    path = astar((0, 0), (3, 4), set(), 10, 10)
    assert path is not None
    assert len(path) == heuristic((0, 0), (3, 4)) == 7
    assert path[-1] == (3, 4)


def test_path_steps_are_adjacent():
    path = astar((1, 1), (4, 5), {(2, 2), (2, 3)}, 10, 10)
    assert path is not None
    prev = (1, 1)
    for cell in path:
        assert abs(cell[0] - prev[0]) + abs(cell[1] - prev[1]) == 1
        assert cell not in {(2, 2), (2, 3)}
        prev = cell
    assert path[-1] == (4, 5)


def test_returns_none_when_goal_is_fully_blocked():
    blocked = {(x, y) for x in range(3) for y in range(3)}
    assert astar((0, 0), (2, 2), blocked, 3, 3) is None


def test_returns_none_when_a_wall_cuts_the_board():
    # A full vertical wall at x=1 on a 3x3 board; start left, goal right.
    blocked = {(1, 0), (1, 1), (1, 2)}
    assert astar((0, 1), (2, 1), blocked, 3, 3) is None


def test_start_equals_goal_returns_empty_path():
    assert astar((1, 1), (1, 1), set(), 5, 5) == []
