# Asteroid Call

A small arcade-style space shooter built with Python and [pygame](https://www.pygame.org/). You pilot a triangular ship in the middle of the screen while asteroids drift in from the edges. Shoot them to break them into smaller pieces, and don't let one touch you.

## Demo

https://github.com/user-attachments/assets/cebd8b67-74b9-478d-984e-f61c41195f5d

## Requirements

- Python 3.13 or newer (pinned in `.python-version`)
- [pygame](https://www.pygame.org/) 2.6.1
- [uv](https://docs.astral.sh/uv/) (recommended; the project uses `pyproject.toml` and `uv.lock`)

## Getting started

With uv:

```bash
uv sync          # create .venv and install pygame
uv run main.py   # start the game
```

Without uv:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pygame==2.6.1
python main.py
```

## Controls

| Key     | Action                 |
| ------- | ---------------------- |
| `W`     | Move forward           |
| `S`     | Move backward          |
| `A`     | Rotate left            |
| `D`     | Rotate right           |
| `Space` | Shoot (0.3 s cooldown) |

Close the window to quit. The game also ends, printing `Game over!`, when an asteroid hits the ship.

## Gameplay

- Every 0.8 seconds a new asteroid appears just off a random edge of the screen and drifts inward at a random speed (40–100 px/s) and a slightly randomized angle.
- Asteroids come in three sizes: radius 20, 40 or 60.
- A shot that hits a large or medium asteroid splits it into two asteroids one size smaller. They fly apart at a random angle of 20–50° from the original's path, 20% faster.
- A shot that hits the smallest asteroid destroys it.

## Project structure

| File               | Purpose                                                                                                               |
| ------------------ | --------------------------------------------------------------------------------------------------------------------- |
| `main.py`          | Entry point. Sets up pygame and the sprite groups, runs the 60 FPS game loop, and checks for collisions.              |
| `constants.py`     | Tunable settings: screen size, player speed and turn rate, asteroid sizes and spawn rate, shot speed and cooldown.    |
| `circleshape.py`   | `CircleShape`, the base class for every game object: position, velocity, radius and circle-to-circle collision.       |
| `player.py`        | `Player`: the ship. Reads keyboard input, moves and rotates, draws itself as a triangle and fires shots.              |
| `shot.py`          | `Shot`: a projectile that moves in a straight line.                                                                   |
| `asteroid.py`      | `Asteroid`: moves in a straight line and splits into two smaller asteroids when shot.                                 |
| `asteroidfield.py` | `AsteroidField`: an invisible sprite that spawns new asteroids at the screen edges on a timer.                        |
| `logger.py`        | Debug logging: `log_state()` writes game-state snapshots and `log_event()` records game events, both as JSON Lines. |

### How the pieces fit together

`main.py` creates four `pygame.sprite.Group`s:

- `updatable`: everything whose `update(dt)` is called each frame
- `drawable`: everything whose `draw(screen)` is called each frame
- `asteroids`: all asteroids, used for collision checks
- `shots`: all shots, used for collision checks

Each class has a `containers` attribute that lists the groups it belongs to. `CircleShape.__init__` passes those groups to `pygame.sprite.Sprite`, so a new object joins the right groups as soon as it is created. That is why `Asteroid.split()` and `Player.shoot()` can just construct new objects without touching the groups directly.

Each frame the game loop:

1. Logs a state snapshot (about once per second).
2. Handles window events (quit).
3. Calls `update(dt)` on every updatable sprite, where `dt` is the seconds since the last frame.
4. Ends the game if any asteroid collides with the player.
5. For each shot that hits an asteroid, removes the shot and splits the asteroid.
6. Draws every drawable sprite and flips the display.

## Configuration

All tuning values live in `constants.py`:

| Constant                        | Default | Meaning                                       |
| ------------------------------- | ------- | --------------------------------------------- |
| `SCREEN_WIDTH`, `SCREEN_HEIGHT` | 1280, 720 | Window size in pixels                       |
| `PLAYER_RADIUS`                 | 20      | Ship size (also its hitbox)                   |
| `PLAYER_SPEED`                  | 200     | Movement speed (px/s)                         |
| `PLAYER_TURN_SPEED`             | 300     | Rotation speed (degrees/s)                    |
| `PLAYER_SHOOT_SPEED`            | 500     | Shot speed (px/s)                             |
| `PLAYER_SHOOT_COOLDOWN_SECONDS` | 0.3     | Minimum time between shots                    |
| `SHOT_RADIUS`                   | 5       | Shot size                                     |
| `ASTEROID_MIN_RADIUS`           | 20      | Radius of the smallest asteroid               |
| `ASTEROID_KINDS`                | 3       | Number of asteroid sizes                      |
| `ASTEROID_MAX_RADIUS`           | 60      | Derived: `ASTEROID_MIN_RADIUS * ASTEROID_KINDS` |
| `ASTEROID_SPAWN_RATE_SECONDS`   | 0.8     | Time between asteroid spawns                  |
| `LINE_WIDTH`                    | 2       | Outline thickness for all shapes              |

## Logging

`logger.py` writes two files to the working directory, and each run overwrites them:

- **`game_state.jsonl`**: about one snapshot per second for the first 16 seconds. Each snapshot holds the frame number, screen size, and a sample of up to 10 sprites per group (position, velocity, radius, rotation). `log_state()` finds this data by reading the local variables of the function that calls it, so it must be called from inside `main()`.
- **`game_events.jsonl`**: one line per event, with a timestamp and frame number. The game currently logs these events:
  - `asteroid_shot`: a shot hit an asteroid
  - `asteroid_split`: an asteroid broke into two
  - `player_hit`: the player was hit (game over)

Example event:

```json
{"timestamp": "16:26:58.494", "elapsed_s": 6, "frame": 333, "type": "asteroid_shot"}
```

## Known limitations

- There's no screen wrapping. The player, shots and asteroids can leave the screen, and objects that leave are never removed.
- There's no score, no lives and no restart. A single hit ends the game.
- The collision loop doesn't stop checking an asteroid after it's been split, so two shots that hit the same asteroid in the same frame can split it twice.
