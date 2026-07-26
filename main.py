import os
import random
import sys
import time

from core import Direction, apply_direction, initial_state, render, step
from result import Err, Ok


WIDTH = 30
HEIGHT = 15


def clear_screen() -> None:
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()


def hide_cursor() -> None:
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()


def show_cursor() -> None:
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()


def setup_windows_input():
    import msvcrt

    def read_key():
        if not msvcrt.kbhit():
            return None
        ch = msvcrt.getch()
        if ch in (b"\x00", b"\xe0"):
            if msvcrt.kbhit():
                msvcrt.getch()
            return None
        try:
            return ch.decode("utf-8").lower()
        except UnicodeDecodeError:
            return None

    return read_key


def setup_unix_input():
    import select
    import termios
    import tty

    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    tty.setcbreak(fd)

    def read_key():
        if select.select([sys.stdin], [], [], 0)[0]:
            return sys.stdin.read(1).lower()
        return None

    def restore():
        termios.tcsetattr(fd, termios.TCSADRAIN, old)

    return read_key, restore


def key_to_direction(key):
    if key == "w":
        return Direction.UP
    if key == "s":
        return Direction.DOWN
    if key == "a":
        return Direction.LEFT
    if key == "d":
        return Direction.RIGHT
    return None


def draw(state) -> None:
    clear_screen()
    sys.stdout.write(render(state))
    sys.stdout.flush()


def run() -> None:
    restore = None
    if os.name == "nt":
        read_key = setup_windows_input()
    else:
        read_key, restore = setup_unix_input()

    hide_cursor()
    started = initial_state(WIDTH, HEIGHT, random.randrange(WIDTH * HEIGHT))
    if isinstance(started, Err):
        show_cursor()
        if restore is not None:
            restore()
        print(started.error)
        return

    state = started.value
    message = "fim de jogo"

    try:
        while True:
            draw(state)
            key = read_key()
            if key == "q":
                message = "jogo interrompido"
                break

            direction = key_to_direction(key)
            if direction is not None:
                state = apply_direction(state, direction)

            time.sleep(state.delay)
            result = step(state, random.randrange(WIDTH * HEIGHT))
            if isinstance(result, Ok):
                state = result.value
            else:
                message = result.error
                break
    finally:
        show_cursor()
        if restore is not None:
            restore()

    draw(state)
    print()
    print(message)
    print(f"pontuacao final: {state.score}")


if __name__ == "__main__":
    run()
