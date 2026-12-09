"""A small keyboard-controlled snake game. Run with: python3 snake.py"""
import json
import math
import random
import time
import turtle
from pathlib import Path

TK_SILENCE_DEPRECATION=1
WINDOW_WIDTH, WINDOW_HEIGHT = 600, 650
STEP, LIMIT = 20, 280
INITIAL_DELAY, MIN_DELAY = 120, 60
DIFFICULTIES = {
    "1": ("Easy", 170, 90, 2, False),
    "2": ("Medium", INITIAL_DELAY, MIN_DELAY, 1, False),
    "3": ("Hard", 80, 45, 1, True),
}
GRID = range(-LIMIT, LIMIT + 1, STEP)
DIRECTIONS = {"Up": (0, STEP), "Down": (0, -STEP),
              "Left": (-STEP, 0), "Right": (STEP, 0)}
ASSET_DIR = Path(__file__).parent
HIGH_SCORE_FILE = ASSET_DIR / "high_scores.json"
PLAYER_COLOR, BOT_COLOR = "#FF0D0C", "#1769E8"
BOT_RESPAWN_SECONDS = 10
BONUS_APPLE_COUNT = 50


class SnakeGame:
    def __init__(self):
        self.screen = turtle.Screen()
        self.screen.title("Snake Game")
        self.screen.setup(width=WINDOW_WIDTH, height=WINDOW_HEIGHT)
        self.screen.bgcolor("#00890C")
        self.screen.tracer(0)
        self.screen.onkeypress(self.restart, "r")
        self.screen.onkeypress(self.restart, "R")
        self.screen.onkeypress(self.return_to_title, "t")
        self.screen.onkeypress(self.return_to_title, "T")
        for key in DIFFICULTIES:
            self.screen.onkeypress(lambda key=key: self.choose_difficulty(key), key)
        for key in DIRECTIONS:
            self.screen.onkeypress(lambda key=key: self.turn(key), key)
        self.screen.listen()

        border = self.make_turtle("black")
        border.hideturtle()
        border.pensize(3)
        border.goto(-290, -290)
        border.pendown()
        for _ in range(4):
            border.forward(580)
            border.left(90)
        border.penup()

        self.head = self.make_turtle(PLAYER_COLOR, "square")
        self.food = self.make_turtle(PLAYER_COLOR)
        self.bot_head = self.make_turtle(BOT_COLOR, "square")
        self.bot_food = self.make_turtle(BOT_COLOR)
        self.scoreboard = self.make_turtle("white")
        self.scoreboard.hideturtle()
        self.respawn_notice = self.make_turtle("white")
        self.respawn_notice.hideturtle()
        self.message = self.make_turtle("white")
        self.message.hideturtle()
        self.segments = []
        self.bot_segments = []
        self.bonus_apples = []
        self.high_scores = self.load_high_scores()
        self.state = "title"
        self.running = False
        self.delay = INITIAL_DELAY
        self.player_apple_shape = self.register_apple("apple_red.gif")
        self.blue_apple_shape = self.register_apple("blue_apple.gif")
        self.food.shape(self.player_apple_shape)
        self.bot_food.shape(self.blue_apple_shape)
        self.show_title()
        # One timer chain remains active even when a game is restarted.
        self.tick()

    @staticmethod
    def make_turtle(color, shape="classic"):
        item = turtle.Turtle(shape=shape)
        item.speed(0)
        item.penup()
        item.color(color)
        return item

    def register_apple(self, filename):
        path = ASSET_DIR / filename
        if path.exists():
            self.screen.register_shape(str(path))
            return str(path)
        return "circle"

    @staticmethod
    def load_high_scores():
        scores = {mode[0]: 0 for mode in DIFFICULTIES.values()}
        try:
            saved = json.loads(HIGH_SCORE_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return scores
        if isinstance(saved, dict):
            for name in scores:
                value = saved.get(name)
                if type(value) is int and value >= 0:
                    scores[name] = value
        return scores

    def save_high_scores(self):
        try:
            temporary = HIGH_SCORE_FILE.with_suffix(".tmp")
            temporary.write_text(json.dumps(self.high_scores, indent=2) + "\n",
                                 encoding="utf-8")
            temporary.replace(HIGH_SCORE_FILE)
        except OSError as error:
            print(f"Could not save high scores: {error}")

    def show_title(self):
        self.state = "title"
        self.running = False
        self.delay = INITIAL_DELAY
        for segment in self.segments + self.bot_segments:
            segment.hideturtle()
        self.segments.clear()
        self.bot_segments.clear()
        for item in (self.head, self.bot_head, self.food, self.bot_food):
            item.hideturtle()
        self.hide_bonus_apples()
        self.scoreboard.clear()
        self.respawn_notice.clear()
        self.respawn_displayed = None
        self.message.clear()
        for y, text, size in (
            (130, "SNAKE GAME", 32),
            (75, "Choose a difficulty", 19),
            (25, f"1  Easy       High Score: {self.high_scores['Easy']}", 17),
            (-10, f"2  Medium   High Score: {self.high_scores['Medium']}", 17),
            (-45, f"3  Hard      High Score: {self.high_scores['Hard']}", 17),
            (-95, "Use the arrow keys to move!", 15),
        ):
            self.message.goto(0, y)
            self.message.write(text, align="center", font=("Arial", size, "bold"))
        self.screen.update()

    def return_to_title(self):
        if self.state == "game_over":
            self.show_title()

    def choose_difficulty(self, key):
        if self.state != "title":
            return
        (self.difficulty_name, self.initial_delay, self.min_delay,
         self.bot_move_every, self.bot_avoids_tail) = DIFFICULTIES[key]
        self.state = "playing"
        self.restart()

    def restart(self):
        if self.state == "title":
            return
        for segment in self.segments:
            segment.hideturtle()
            segment.goto(1000, 1000)
        self.segments.clear()
        for segment in self.bot_segments:
            segment.hideturtle()
            segment.goto(1000, 1000)
        self.bot_segments.clear()
        self.hide_bonus_apples()
        self.score = 0
        self.delay = self.initial_delay
        self.direction = (0, 0)
        self.pending_direction = None
        self.bot_move_count = 0
        self.state = "playing"
        self.running = True
        self.bot_alive = True
        self.bot_respawn_at = None
        self.respawn_displayed = None
        self.respawn_notice.clear()
        self.head.goto(0, 0)
        self.head.showturtle()
        self.bot_head.goto(200, 180)
        self.bot_head.showturtle()
        self.food.hideturtle()
        self.bot_food.hideturtle()
        self.message.clear()
        self.place_food()
        self.place_bot_food()
        self.update_score()
        self.screen.update()

    def turn(self, key):
        candidate = DIRECTIONS[key]
        # Only one turn per move prevents rapid key presses reversing the snake.
        if self.running and self.pending_direction is None:
            if candidate != (-self.direction[0], -self.direction[1]):
                self.pending_direction = candidate

    def update_score(self):
        self.scoreboard.clear()
        self.scoreboard.goto(0, 292)
        best = self.high_scores[self.difficulty_name]
        self.scoreboard.write(f"{self.difficulty_name}   Score: {self.score}   High Score: {best}",
                              align="center", font=("Arial", 16, "bold"))

    def add_points(self, points):
        self.score += points
        if self.score > self.high_scores[self.difficulty_name]:
            self.high_scores[self.difficulty_name] = self.score
            self.save_high_scores()
        self.delay = max(self.min_delay, self.initial_delay - self.score * 2)
        self.update_score()

    def update_respawn_notice(self):
        if self.bot_alive or not self.running:
            notice = None
        else:
            remaining = math.ceil(self.bot_respawn_at - time.monotonic())
            notice = (f"Bot respawning in {remaining}" if remaining > 0
                      else "Bot waiting for open space")
        if notice != self.respawn_displayed:
            self.respawn_notice.clear()
            if notice:
                self.respawn_notice.goto(0, 262)
                self.respawn_notice.write(notice, align="center",
                                          font=("Arial", 16, "bold"))
            self.respawn_displayed = notice

    def place_apple(self, apple, other):
        occupied = {self.position(self.head)}
        occupied.update(self.position(s) for s in self.segments)
        if self.bot_alive:
            occupied.add(self.position(self.bot_head))
            occupied.update(self.position(s) for s in self.bot_segments)
        other_pos = self.position(other) if other.isvisible() else None
        if other_pos:
            occupied.add(other_pos)
        bonus_positions = [self.position(item) for item in self.bonus_apples if item.isvisible()]
        occupied.update(bonus_positions)
        available = [(x, y) for x in GRID for y in GRID if (x, y) not in occupied]
        if not available:
            apple.hideturtle()
            return False
        fruit_positions = bonus_positions + ([other_pos] if other_pos else [])
        separated = [(x, y) for x, y in available
                     if all(max(abs(x - other_x), abs(y - other_y)) >= 2 * STEP
                            for other_x, other_y in fruit_positions)]
        apple.goto(random.choice(separated or available))
        apple.showturtle()
        return True

    def place_food(self):
        return self.place_apple(self.food, self.bot_food)

    def place_bot_food(self):
        return self.place_apple(self.bot_food, self.food)

    def hide_bonus_apples(self):
        for apple in self.bonus_apples:
            apple.hideturtle()

    def spawn_bonus_apples(self):
        while len(self.bonus_apples) < BONUS_APPLE_COUNT:
            apple = self.make_turtle(PLAYER_COLOR)
            apple.shape(self.player_apple_shape)
            apple.hideturtle()
            self.bonus_apples.append(apple)
        occupied = {self.position(self.head)}
        occupied.update(self.position(segment) for segment in self.segments)
        fruit_positions = [self.position(apple) for apple in (self.food, self.bot_food)
                           if apple.isvisible()]
        occupied.update(fruit_positions)
        cells = [(x, y) for x in GRID for y in GRID if (x, y) not in occupied]
        random.shuffle(cells)
        chosen = []
        for cell in cells:
            if all(max(abs(cell[0] - x), abs(cell[1] - y)) >= 2 * STEP
                   for x, y in fruit_positions + chosen):
                chosen.append(cell)
                if len(chosen) == BONUS_APPLE_COUNT:
                    break
        if len(chosen) < BONUS_APPLE_COUNT:
            for cell in cells:
                if cell not in chosen:
                    chosen.append(cell)
                    if len(chosen) == BONUS_APPLE_COUNT:
                        break
        for apple, cell in zip(self.bonus_apples, chosen):
            apple.goto(cell)
            apple.showturtle()

    @staticmethod
    def position(item):
        return round(item.xcor()), round(item.ycor())

    def move_player(self):
        if self.direction == (0, 0):
            return True
        old_head = self.position(self.head)
        next_pos = (old_head[0] + self.direction[0], old_head[1] + self.direction[1])
        eaten_apple = None
        if self.food.isvisible() and next_pos == self.position(self.food):
            eaten_apple = self.food
        elif not self.bot_alive:
            eaten_apple = next((apple for apple in self.bonus_apples
                                if apple.isvisible() and next_pos == self.position(apple)), None)
        body = [self.position(s) for s in self.segments]
        occupied = body if eaten_apple else body[:-1]
        if (abs(next_pos[0]) > LIMIT or abs(next_pos[1]) > LIMIT or
                next_pos in occupied or
                (self.bot_alive and (next_pos == self.position(self.bot_head) or
                                     next_pos in [self.position(s) for s in self.bot_segments]))):
            self.end_game()
            return False
        if eaten_apple:
            self.grow_player(1)
        for i in range(len(self.segments) - 1, 0, -1):
            self.segments[i].goto(self.segments[i - 1].position())
        if self.segments:
            self.segments[0].goto(old_head)
        self.head.goto(next_pos)
        if eaten_apple:
            self.add_points(1)
            if eaten_apple is self.food:
                if not self.place_food():
                    self.end_game(won=True)
            else:
                eaten_apple.hideturtle()
        return True

    def grow_player(self, count):
        tail = self.position(self.segments[-1]) if self.segments else self.position(self.head)
        for _ in range(count):
            segment = self.make_turtle(PLAYER_COLOR, "square")
            segment.goto(tail)
            self.segments.append(segment)

    def kill_bot(self):
        self.bot_alive = False
        self.bot_move_count = 0
        self.bot_respawn_at = time.monotonic() + BOT_RESPAWN_SECONDS
        self.bot_head.hideturtle()
        for segment in self.bot_segments:
            segment.hideturtle()
        self.bot_segments.clear()
        self.grow_player(5)
        self.add_points(5)
        self.spawn_bonus_apples()
        self.update_respawn_notice()

    def respawn_bot(self):
        if self.bot_alive or time.monotonic() < self.bot_respawn_at:
            return
        occupied = {self.position(self.head), self.position(self.food),
                    self.position(self.bot_food)}
        occupied.update(self.position(s) for s in self.segments)
        head_x, head_y = self.position(self.head)
        dx, dy = self.direction
        forward = {(head_x + dx * distance - dy * side,
                    head_y + dy * distance + dx * side)
                   for distance in range(1, 9) for side in range(-2, 3)}
        available = [(x, y) for x in GRID for y in GRID
                     if (x, y) not in occupied and (x, y) not in forward and
                     abs(x - head_x) + abs(y - head_y) >= 6 * STEP]
        if available:
            self.hide_bonus_apples()
            self.bot_head.goto(random.choice(available))
            self.bot_head.showturtle()
            self.bot_alive = True
            self.bot_move_count = 0
            self.bot_respawn_at = None

    def choose_bot_direction(self):
        current = self.position(self.bot_head)
        target = self.position(self.bot_food)
        options = list(DIRECTIONS.values())
        random.shuffle(options)
        body = {self.position(s) for s in self.bot_segments}
        safe = []
        for option in options:
            candidate = (current[0] + option[0], current[1] + option[1])
            if (abs(candidate[0]) <= LIMIT and abs(candidate[1]) <= LIMIT and
                    candidate not in body and
                    candidate != self.position(self.head)):
                safe.append((abs(candidate[0] - target[0]) + abs(candidate[1] - target[1]), option))
        if not safe:
            return (0, 0)
        if self.bot_avoids_tail:
            player_tail = {self.position(s) for s in self.segments}
            evasive = [(distance, option) for distance, option in safe
                       if (current[0] + option[0], current[1] + option[1]) not in player_tail]
            if evasive:
                safe = evasive
        return min(safe, key=lambda item: item[0])[1]

    def move_bot(self):
        direction = self.choose_bot_direction()
        if direction == (0, 0):
            return
        old_head = self.position(self.bot_head)
        next_pos = (old_head[0] + direction[0], old_head[1] + direction[1])
        eating = next_pos == self.position(self.bot_food)
        bot_body = [self.position(s) for s in self.bot_segments]
        if next_pos in bot_body or abs(next_pos[0]) > LIMIT or abs(next_pos[1]) > LIMIT:
            return
        player_tail = {self.position(s) for s in self.segments}
        if next_pos in player_tail:
            self.kill_bot()
            return
        if next_pos == self.position(self.head):
            self.end_game()
            return
        if eating:
            segment = self.make_turtle(BOT_COLOR, "square")
            segment.goto(self.position(self.bot_segments[-1]) if self.bot_segments else old_head)
            self.bot_segments.append(segment)
        for i in range(len(self.bot_segments) - 1, 0, -1):
            self.bot_segments[i].goto(self.bot_segments[i - 1].position())
        if self.bot_segments:
            self.bot_segments[0].goto(old_head)
        self.bot_head.goto(next_pos)
        if eating:
            self.place_bot_food()

    def end_game(self, won=False):
        self.state = "game_over"
        self.running = False
        self.hide_bonus_apples()
        self.update_respawn_notice()
        self.message.clear()
        self.message.goto(0, 10)
        self.message.write("You win!" if won else "Game over!", align="center",
                           font=("Arial", 28, "bold"))
        self.message.goto(0, -25)
        self.message.write("R: Play again    T: Title screen", align="center",
                           font=("Arial", 16, "bold"))

    def tick(self):
        if self.running:
            if self.pending_direction is not None:
                self.direction = self.pending_direction
                self.pending_direction = None
            self.move_player()
            if self.running:
                if not self.bot_alive:
                    self.respawn_bot()
                if self.bot_alive and self.direction != (0, 0):
                    self.bot_move_count += 1
                    if self.bot_move_count >= self.bot_move_every:
                        self.bot_move_count = 0
                        self.move_bot()
            self.update_respawn_notice()
        self.screen.update()
        self.screen.ontimer(self.tick, self.delay)


if __name__ == "__main__":
    SnakeGame()
    turtle.mainloop()
