from enum import Enum, auto
from typing import NamedTuple, Optional, Tuple

from result import Err, Ok, Result


class Direction(Enum):
    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()


class Point(NamedTuple):
    x: int
    y: int


class GameState(NamedTuple):
    snake: Tuple[Point, ...]
    direction: Direction
    fruit: Point
    score: int
    delay: float
    width: int
    height: int


DELTA = {
    Direction.UP: Point(0, -1),
    Direction.DOWN: Point(0, 1),
    Direction.LEFT: Point(-1, 0),
    Direction.RIGHT: Point(1, 0),
}

OPPOSITE = {
    Direction.UP: Direction.DOWN,
    Direction.DOWN: Direction.UP,
    Direction.LEFT: Direction.RIGHT,
    Direction.RIGHT: Direction.LEFT,
}

INITIAL_DELAY = 0.20
MIN_DELAY = 0.05
DELAY_STEP = 0.01


def contains(points: Tuple[Point, ...], point: Point) -> bool:
    if points == ():
        return False
    head, *tail = points
    if head == point:
        return True
    return contains(tuple(tail), point)


def length(points: Tuple[Point, ...]) -> int:
    if points == ():
        return 0
    _, *tail = points
    return 1 + length(tuple(tail))


def wrap(point: Point, width: int, height: int) -> Point:
    return Point(point.x % width, point.y % height)


def move_point(point: Point, direction: Direction) -> Point:
    d = DELTA[direction]
    return Point(point.x + d.x, point.y + d.y)


def apply_direction(state: GameState, direction: Direction) -> GameState:
    if direction == OPPOSITE[state.direction]:
        return state
    return state._replace(direction=direction)


def grow(snake: Tuple[Point, ...], head: Point) -> Tuple[Point, ...]:
    return (head,) + snake


def slide(snake: Tuple[Point, ...], head: Point) -> Tuple[Point, ...]:
    if snake == ():
        return (head,)
    return (head,) + snake[:-1]


def all_cells(width: int, height: int, x: int = 0, y: int = 0) -> Tuple[Point, ...]:
    if y >= height:
        return ()
    if x >= width:
        return all_cells(width, height, 0, y + 1)
    return (Point(x, y),) + all_cells(width, height, x + 1, y)


def filter_free(
    cells: Tuple[Point, ...],
    occupied: Tuple[Point, ...],
) -> Tuple[Point, ...]:
    if cells == ():
        return ()
    head, *tail = cells
    rest = filter_free(tuple(tail), occupied)
    if contains(occupied, head):
        return rest
    return (head,) + rest


def free_cells(state: GameState) -> Tuple[Point, ...]:
    return filter_free(all_cells(state.width, state.height), state.snake)


def pick_nth(cells: Tuple[Point, ...], n: int) -> Optional[Point]:
    if cells == ():
        return None
    if n == 0:
        return cells[0]
    return pick_nth(cells[1:], n - 1)


def place_fruit(state: GameState, index: int) -> Result:
    cells = free_cells(state)
    if cells == ():
        return Err("sem espaco para fruta")
    fruit = pick_nth(cells, index % length(cells))
    return Ok(state._replace(fruit=fruit))


def faster(delay: float) -> float:
    next_delay = delay - DELAY_STEP
    if next_delay < MIN_DELAY:
        return MIN_DELAY
    return next_delay


def step(state: GameState, fruit_index: int) -> Result:
    raw_head = move_point(state.snake[0], state.direction)
    head = wrap(raw_head, state.width, state.height)

    if contains(state.snake, head):
        return Err("colisao com o corpo")

    if head == state.fruit:
        grown = state._replace(
            snake=grow(state.snake, head),
            score=state.score + 1,
            delay=faster(state.delay),
        )
        return place_fruit(grown, fruit_index)

    return Ok(state._replace(snake=slide(state.snake, head)))


def initial_snake(width: int, height: int) -> Tuple[Point, ...]:
    cx = width // 2
    cy = height // 2
    return (Point(cx, cy), Point(cx - 1, cy), Point(cx - 2, cy))


def initial_state(width: int, height: int, fruit_index: int) -> Result:
    snake = initial_snake(width, height)
    base = GameState(
        snake=snake,
        direction=Direction.RIGHT,
        fruit=Point(0, 0),
        score=0,
        delay=INITIAL_DELAY,
        width=width,
        height=height,
    )
    return place_fruit(base, fruit_index)


def cell_glyph(state: GameState, point: Point) -> str:
    if point == state.snake[0]:
        return "O "
    if contains(state.snake, point):
        return "o "
    if point == state.fruit:
        return "* "
    return "  "


def render_row(state: GameState, y: int, x: int = 0) -> str:
    if x >= state.width:
        return ""
    return cell_glyph(state, Point(x, y)) + render_row(state, y, x + 1)


def render_board(state: GameState, y: int = 0) -> str:
    if y >= state.height:
        return ""
    border = "+" + ("-" * (state.width * 2)) + "+\n"
    if y == 0:
        return border + "|" + render_row(state, y) + "|\n" + render_board(state, y + 1)
    if y == state.height - 1:
        return "|" + render_row(state, y) + "|\n" + border
    return "|" + render_row(state, y) + "|\n" + render_board(state, y + 1)


def render(state: GameState) -> str:
    status = f"Pontos: {state.score} | WASD: mover | q: sair"
    return status + "\n" + render_board(state)
