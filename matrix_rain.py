#!/usr/bin/env python3
"""
Matrix Rain — Digital rain effect in your terminal.
Inspired by The Matrix (1999). Pure Python, no dependencies.

Usage: python3 matrix_rain.py
Exit:  Ctrl+C or 'q'
"""

import curses
import random
import time

# Character pools
KATAKANA = [chr(c) for c in range(0x30A0, 0x30FF)]
LATIN = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
DIGITS = list("0123456789")
SYMBOLS = list("@#$%&*<>{}[]|/\\~^")
CHARS = KATAKANA + LATIN + DIGITS + SYMBOLS


class Stream:
    """A single falling column of characters."""

    def __init__(self, col: int, max_row: int):
        self.col = col
        self.max_row = max_row
        self.reset()

    def reset(self):
        self.head = random.randint(-self.max_row, -1)
        self.length = random.randint(4, self.max_row // 2)
        self.speed = random.choice([1, 1, 1, 2, 2, 3])
        self.chars = [random.choice(CHARS) for _ in range(self.length)]

    def advance(self):
        self.head += self.speed
        # Randomly mutate a character for that "flickering" look
        if self.chars and random.random() < 0.3:
            idx = random.randint(0, len(self.chars) - 1)
            self.chars[idx] = random.choice(CHARS)

    @property
    def tail(self) -> int:
        return self.head - self.length

    @property
    def is_offscreen(self) -> bool:
        return self.tail > self.max_row


def main(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(50)

    # Color setup
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_GREEN, -1)      # normal green
    curses.init_pair(2, curses.COLOR_WHITE, -1)       # bright head
    curses.init_pair(3, curses.COLOR_GREEN, -1)       # dim tail (same, bold off)

    green = curses.color_pair(1)
    bright = curses.color_pair(2) | curses.A_BOLD
    dim = curses.color_pair(3) | curses.A_DIM

    rows, cols = stdscr.getmaxyx()
    streams: list[Stream] = []

    # One stream per column (with some gaps for realism)
    for c in range(cols - 1):
        if random.random() < 0.6:
            streams.append(Stream(c, rows))

    while True:
        key = stdscr.getch()
        if key in (ord("q"), ord("Q"), 27):  # q, Q, or ESC
            break

        # Handle resize
        new_rows, new_cols = stdscr.getmaxyx()
        if new_rows != rows or new_cols != cols:
            rows, cols = new_rows, new_cols
            streams = [
                Stream(c, rows)
                for c in range(cols - 1)
                if random.random() < 0.6
            ]
            stdscr.clear()

        stdscr.erase()

        for s in streams:
            s.advance()

            for i in range(s.length):
                y = s.head - i
                if 0 <= y < rows and 0 <= s.col < cols - 1:
                    ch = s.chars[i % len(s.chars)]
                    if i == 0:
                        attr = bright
                    elif i < s.length // 3:
                        attr = green | curses.A_BOLD
                    else:
                        attr = dim
                    try:
                        stdscr.addstr(y, s.col, ch, attr)
                    except curses.error:
                        pass

            if s.is_offscreen:
                s.reset()

        stdscr.refresh()
        time.sleep(0.04)


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
    finally:
        print("\n\033[32mWake up, Neo...\033[0m")
