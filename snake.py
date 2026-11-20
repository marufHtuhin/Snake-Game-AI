from collections import deque

DIRECTIONS = {
    "UP": (0, -1),
    "DOWN": (0, 1),
    "LEFT": (-1, 0),
    "RIGHT": (1, 0),
}
OPPOSITE = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}

class Snake:
    def __init__(self, cols, rows):
        cx, cy = cols // 2, rows // 2
        self.body = deque([(cx, cy), (cx - 1, cy), (cx - 2, cy)])
        self.direction = "RIGHT"
        self.grow_pending = 0
        # Buffered inputs: fast keypresses between moves are queued and
        # applied one per move, so a quick two-key turn cannot kill the
        # snake by skipping the intermediate direction.
        self._queue = deque(maxlen=3)

    @property
    def head(self):
        return self.body[0]

    def set_direction(self, direction):
        # Queue the input instead of applying it immediately. Validity is
        # checked against the last queued direction (or the current one
        # when the queue is empty), so a rapid UP-then-LEFT turn while
        # moving RIGHT is kept in order instead of collapsing to LEFT.
        if direction not in DIRECTIONS:
            return
        reference = self._queue[-1] if self._queue else self.direction
        if direction == OPPOSITE[reference] or direction == reference:
            return
        self._queue.append(direction)

    def apply_queue(self):
        """Apply the next queued direction (one per move)."""
        if not self._queue:
            return
        direction = self._queue.popleft()
        # Safety net: never reverse into ourselves, even if the queue was
        # built against a stale reference.
        if direction != OPPOSITE[self.direction]:
            self.direction = direction

    def next_head(self, direction=None):
        dx, dy = DIRECTIONS[direction or self.direction]
        return (self.head[0] + dx, self.head[1] + dy)

    def move(self, direction=None):
        if direction:
            # A direction passed to move() takes effect for this move:
            # queue it, then apply it right away.
            self.set_direction(direction)
            self.apply_queue()
        new_head = self.next_head()
        self.body.appendleft(new_head)
        if self.grow_pending:
            self.grow_pending -= 1
        else:
            self.body.pop()

    def grow(self):
        self.grow_pending += 1
