import random
import tkinter as tk
from collections import deque
from tkinter import messagebox


class SnakeGame:
    FOOD_PER_LEVEL = 5

    def __init__(self, width=20, height=20, rng=None):
        if width < 4 or height < 4:
            raise ValueError("Board dimensions must be at least 4")
        self.width = width
        self.height = height
        self.rng = rng or random.Random()
        self.reset()

    def reset(self):
        center = (self.width // 2, self.height // 2)
        self.snake = deque([center, (center[0] - 1, center[1]), (center[0] - 2, center[1])])
        self.direction = (1, 0)
        self.score = 0
        self.level = 1
        self.obstacles = set()
        self.game_over = False
        self.game_over_reason = ""
        self.food = self._place_food()

    @property
    def tick_interval(self):
        return max(55, 130 - (self.level - 1) * 12)

    def turn(self, direction):
        directions = {
            "up": (0, -1),
            "down": (0, 1),
            "left": (-1, 0),
            "right": (1, 0),
        }
        if direction not in directions:
            return False
        new_direction = directions[direction]
        if new_direction != (-self.direction[0], -self.direction[1]):
            self.direction = new_direction
            return True
        return False

    def step(self):
        if self.game_over:
            return False

        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        next_head = (head_x + dx, head_y + dy)
        growing = next_head == self.food
        body = list(self.snake) if growing else list(self.snake)[:-1]

        if not (0 <= next_head[0] < self.width and 0 <= next_head[1] < self.height):
            self._end_game("You hit the wall!")
            return False
        if next_head in body:
            self._end_game("You ran into yourself!")
            return False
        if next_head in self.obstacles:
            self._end_game("You hit an obstacle!")
            return False

        self.snake.appendleft(next_head)
        if growing:
            self.score += 1
            new_level = self.score // self.FOOD_PER_LEVEL + 1
            if new_level > self.level:
                self.level = new_level
                self._add_level_obstacles()
            self.food = self._place_food()
            if self.food is None:
                self._end_game("You cleared the board!")
        else:
            self.snake.pop()
        return True

    def _end_game(self, reason):
        self.game_over = True
        self.game_over_reason = reason

    def _add_level_obstacles(self):
        level_index = self.level - 1
        x = 2 + ((level_index - 1) * 5) % (self.width - 4)
        snake_cells = set(self.snake)
        for y in range(2, self.height - 2):
            cell = (x, y)
            if cell not in snake_cells:
                self.obstacles.add(cell)

    def _place_food(self):
        occupied = set(getattr(self, "snake", ())) | getattr(self, "obstacles", set())
        available = [
            (x, y)
            for x in range(self.width)
            for y in range(self.height)
            if (x, y) not in occupied
        ]
        return self.rng.choice(available) if available else None


class SnakeWindow:
    CELL_SIZE = 26
    BOARD_COLOR = "#101a2b"
    TICK_MS = 130

    def __init__(self, root):
        self.root = root
        self.game = SnakeGame()
        self._game_over_shown = False
        self.root.title("Neon Snake")
        self.root.resizable(False, False)
        self.root.configure(background="#0b1220")

        header = tk.Frame(root, background="#0b1220", padx=14, pady=12)
        header.pack(fill="x")
        tk.Label(
            header,
            text="NEON SNAKE",
            font=("TkDefaultFont", 16, "bold"),
            foreground="#e6f1ff",
            background="#0b1220",
        ).pack(side="left")
        self.status = tk.StringVar()
        tk.Label(
            header,
            textvariable=self.status,
            font=("TkDefaultFont", 10, "bold"),
            foreground="#8fa7c7",
            background="#0b1220",
        ).pack(side="right")

        self.canvas = tk.Canvas(
            root,
            width=self.game.width * self.CELL_SIZE,
            height=self.game.height * self.CELL_SIZE,
            background=self.BOARD_COLOR,
            highlightthickness=1,
            highlightbackground="#273750",
        )
        self.canvas.pack(padx=12, pady=(0, 8))
        tk.Label(
            root,
            text="ARROW KEYS  MOVE     •     SPACE  RESTART",
            font=("TkDefaultFont", 9, "bold"),
            foreground="#627895",
            background="#0b1220",
            pady=8,
        ).pack(fill="x")

        self.root.bind("<Up>", lambda event: self.game.turn("up"))
        self.root.bind("<Down>", lambda event: self.game.turn("down"))
        self.root.bind("<Left>", lambda event: self.game.turn("left"))
        self.root.bind("<Right>", lambda event: self.game.turn("right"))
        self.root.bind("<space>", self.restart)
        self.draw()
        self.root.after(self.game.tick_interval, self.tick)

    def draw(self):
        self.canvas.delete("all")
        size = self.CELL_SIZE
        for x in range(self.game.width + 1):
            self.canvas.create_line(x * size, 0, x * size, self.game.height * size, fill="#17253a")
        for y in range(self.game.height + 1):
            self.canvas.create_line(0, y * size, self.game.width * size, y * size, fill="#17253a")

        for x, y in self.game.obstacles:
            self._draw_cell(x, y, "#5b3b68", "#a05d88")
        if self.game.food is not None:
            self._draw_food(*self.game.food)
        for index, (x, y) in enumerate(reversed(self.game.snake)):
            self._draw_cell(x, y, "#29b87a" if index else "#65f0ad", "")
        if self.game.snake:
            self._draw_eyes(*self.game.snake[0])

        self.status.set(f"SCORE  {self.game.score}     LEVEL  {self.game.level}")

    def _draw_cell(self, x, y, color, outline):
        size = self.CELL_SIZE
        pad = 3
        self.canvas.create_rectangle(
            x * size + pad,
            y * size + pad,
            (x + 1) * size - pad,
            (y + 1) * size - pad,
            fill=color,
            outline=outline,
            width=1,
        )

    def _draw_food(self, x, y):
        size = self.CELL_SIZE
        inset = 6
        self.canvas.create_oval(
            x * size + inset,
            y * size + inset,
            (x + 1) * size - inset,
            (y + 1) * size - inset,
            fill="#ff6685",
            outline="#ffb0bd",
            width=2,
        )

    def _draw_eyes(self, x, y):
        size = self.CELL_SIZE
        dx, dy = self.game.direction
        center_x = x * size + size / 2
        center_y = y * size + size / 2
        side_x, side_y = -dy * 5, dx * 5
        forward_x, forward_y = dx * 5, dy * 5
        for side in (-1, 1):
            eye_x = center_x + forward_x + side * side_x
            eye_y = center_y + forward_y + side * side_y
            self.canvas.create_oval(eye_x - 2, eye_y - 2, eye_x + 2, eye_y + 2, fill="#102033", outline="")

    def tick(self):
        if self.game.game_over:
            return
        self.game.step()
        self.draw()
        if self.game.game_over:
            self._show_game_over()
            return
        self.root.after(self.game.tick_interval, self.tick)

    def _show_game_over(self):
        if self._game_over_shown:
            return
        self._game_over_shown = True
        messagebox.showinfo(
            "Game Over",
            f"{self.game.game_over_reason}\n\nScore: {self.game.score}  |  Level: {self.game.level}\n\nPress Space to play again.",
            parent=self.root,
        )

    def restart(self, event=None):
        self.game.reset()
        self._game_over_shown = False
        self.draw()
        self.root.after(self.game.tick_interval, self.tick)


def main():
    root = tk.Tk()
    SnakeWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
