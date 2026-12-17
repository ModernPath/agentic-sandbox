# Bag check

An X-ray baggage screening game for training sessions on X-ray detection. Suitcases ride a 3D conveyor through a scanner; a dual-energy X-ray image builds up line by line, and the player taps forbidden items (power banks, bottles over 100 ml, scissors) before the bag moves on. Turning dual energy off makes every material grey and scores 1.5×.

## Contract

- **Purpose:** show, hands on, what dual-energy X-ray line detectors give a screener, with a team leaderboard to keep the room playing.
- **Users:** signed-in sandbox users (sign-in is enforced by the host). For a session with guests, create short-lived accounts with `python -m sandbox_host.users create <name>` and disable them afterwards.
- **Inputs:** `POST /api/agents/bag-check/scores` with `{score, found, missed, false_alarms, bags, single_energy}`. The player is the signed-in user.
- **Outputs:** `GET /api/agents/bag-check/leaderboard?limit=10`, the home panel (`/panel`), and the game at `/agents/bag-check/`. The presenter view for a projector is `/agents/bag-check/#leaderboard`.
- **Data:** table `bag_check_scores` (this agent only). Username and game results, kept 30 days.
- **Side effects:** writes to `bag_check_scores` only. No model or network calls.
- **Blocks used:** none.
- **Configuration:** none beyond the host's `DATABASE_URL`.

## CLI

```
python -m bag_check.cli leaderboard [--limit N]
python -m bag_check.cli purge
```

## Credits

three.js r170, MIT licence, vendored in `ui/vendor/three/`. The suitcase and items were modelled in Blender for this agent (`ui/source/build_items.py`).
