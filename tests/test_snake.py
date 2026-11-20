"""Tests for snake.py — movement, growth, reversal guard, direction queue."""

from snake import Snake


def test_move_steps_forward_and_keeps_length():
    snake = Snake(10, 10)
    assert snake.head == (5, 5)
    snake.move()
    assert snake.head == (6, 5)
    assert len(snake.body) == 3


def test_grow_adds_a_segment_on_next_move():
    snake = Snake(10, 10)
    snake.grow()
    snake.move()
    assert len(snake.body) == 4
    snake.move()
    assert len(snake.body) == 4  # only one pending growth


def test_no_180_degree_reversal():
    snake = Snake(10, 10)  # moving RIGHT
    snake.set_direction("LEFT")  # opposite: dropped
    snake.apply_queue()
    assert snake.direction == "RIGHT"
    snake.move()
    assert snake.head == (6, 5)


def test_queue_buffers_two_inputs_in_order():
    snake = Snake(10, 10)  # moving RIGHT
    snake.set_direction("UP")
    snake.set_direction("LEFT")
    snake.apply_queue()
    assert snake.direction == "UP"
    snake.apply_queue()
    assert snake.direction == "LEFT"


def test_queue_drops_opposite_and_duplicate():
    snake = Snake(10, 10)  # moving RIGHT
    snake.set_direction("LEFT")  # opposite of RIGHT: dropped
    snake.set_direction("UP")
    snake.set_direction("UP")  # duplicate of queued UP: dropped
    assert list(snake._queue) == ["UP"]


def test_queue_validates_against_last_queued_direction():
    # RIGHT -> UP -> LEFT is legal in sequence; each input is checked
    # against the previously queued direction, not the current one.
    snake = Snake(10, 10)
    snake.set_direction("UP")
    snake.set_direction("DOWN")  # opposite of queued UP: dropped
    assert list(snake._queue) == ["UP"]


def test_queue_holds_at_most_three_inputs():
    snake = Snake(10, 10)
    for d in ("UP", "LEFT", "DOWN", "RIGHT"):  # all four are valid in turn
        snake.set_direction(d)
    assert len(snake._queue) == 3
    assert list(snake._queue) == ["LEFT", "DOWN", "RIGHT"]


def test_apply_queue_applies_one_per_call():
    snake = Snake(10, 10)
    snake.set_direction("UP")
    snake.set_direction("LEFT")
    snake.apply_queue()
    assert snake.direction == "UP"
    assert list(snake._queue) == ["LEFT"]
    snake.apply_queue()
    assert snake.direction == "LEFT"
    assert list(snake._queue) == []


def test_move_with_direction_applies_it_immediately():
    snake = Snake(10, 10)
    snake.move("UP")
    assert snake.direction == "UP"
    assert snake.head == (5, 4)
