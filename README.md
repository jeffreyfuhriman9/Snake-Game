# Snake Game

Snake Game is a desktop game written in Python using the turtle graphics module. You control a red snake while a blue bot snake searches for blue apples. Choose Easy, Medium, or Hard on the title screen. The bot waits for your first arrow key press before it starts moving.

## Instructions for Build and Use

Steps to run the software:

1. Install Python 3 with tkinter support. Python 3.12.3 and Tk 8.6 are available in this workspace.
2. Keep snake.py, apple_red.gif, and blue_apple.gif together in this folder.
3. Open a terminal in this folder and run python snake.py (or python3 snake.py if that is your Python command). No build step or third-party packages are required.

Instructions for using the software:

1. On the title screen, press 1 for Easy, 2 for Medium, or 3 for Hard. Easy runs more slowly and moves the bot every other game tick. Medium uses the normal pace. Hard is faster, and the bot avoids your tail when it can.
2. Use the arrow keys to steer the red snake. Your first arrow key press starts both snakes moving. The player cannot reverse direction in one move.
3. Eat red apples for one point and one extra segment each. Blue apples are for the bot and cannot be eaten by the player. Avoid the walls, your own body, and the bot.
4. If the bot hits your tail, it disappears for 10 seconds. You gain five points and five segments, and up to 50 temporary red apples appear in open spaces. Each temporary apple can be eaten once for a point and a segment. Any remaining temporary apples disappear when the bot respawns.
5. Press R to restart the current difficulty. After a game ends, press T to return to the title screen. The best score for each difficulty appears there and is saved in high_scores.json.

## Development Environment

To recreate the development environment, you need the following software and/or libraries with the specified versions:

* Python 3.12.3 (the version verified in this workspace).
* Tk 8.6 / tkinter for the turtle window. Some Linux installations package tkinter separately.
* Python standard library modules only: turtle, json, math, random, time, and pathlib. No pip dependencies are needed.

## Useful Websites to Learn More

Official references for the modules used in this project:

* [Python turtle documentation](https://docs.python.org/3/library/turtle.html) — drawing, shapes, keyboard input, and timers.
* [Python tkinter documentation](https://docs.python.org/3/library/tkinter.html) — the windowing system used by turtle.
* [Python json documentation](https://docs.python.org/3/library/json.html) — saving and loading high scores.

## Future Work

Possible improvements for a future version:

* [ ] Add a pause and resume key.
* [ ] Improve the bot's pathfinding when its own body blocks a direct route to an apple.
* [ ] Add optional sound effects for eating apples and defeating the bot.
