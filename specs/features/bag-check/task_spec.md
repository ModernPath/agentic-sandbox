# Task spec: Bag check

**Status:** Built · **Agent:** `agents/bag_check` (`bag-check`) · **Builds on:** [sandbox host](../sandbox-host/task_spec.md), [agent standard](../agent-standard/task_spec.md)

## Goal

A training and demo game for a client session on X-ray detection. Players act as airport baggage screeners: suitcases ride a conveyor through a 3D scanner, a dual-energy X-ray image builds up line by line, and players tap the forbidden items before the bag moves on. A team leaderboard on the host keeps the room competing. The game shows, hands on, why dual-energy line detectors matter: with dual energy off, every material turns grey.

## Scope

In scope:

- The game page at `/agents/bag-check/`, behind the host's sign-in like every agent page.
- Recording each finished game for the signed-in user, and a leaderboard of each user's best score.
- A presenter view of the leaderboard (`#leaderboard`) for a projector.
- A home-page panel with the top scores, a read-only chat tool, and a JSON CLI.

Out of scope:

- Public play without sign-in (the host has no public pages; see the root `AGENTS.md`).
- Real security-screening training. The items, materials, and colours are simplified for a demo.
- Live multiplayer (players play their own games; the leaderboard joins them).

## Behaviour

- **B1 Game.** Six bags per game. Each bag is packed at random from 15 item types (3 forbidden: power bank, bottle over 100 ml, scissors). Two bags per game are clean. The X-ray image is revealed as the bag passes the beam. A correct tap scores 100 plus up to 50 for speed; a wrong tap −25; a missed item −50; releasing a clean bag 100 plus up to 40 for speed. Points earned with dual energy off count 1.5×.
- **B2 Record a game.** When a game ends, the page sends the result: score, found, missed, false alarms, bags, and whether single energy was used. The server records it for the signed-in user. The client cannot choose the user.
- **B3 Validation.** Score is an integer from −2000 to 5000; found, missed, and false alarms are integers from 0 to 100; bags is 1 to 6. Anything else is refused with 422 and a short message.
- **B4 Leaderboard.** The leaderboard lists each user's best score, with the number of games and whether the best game was played in single energy, highest first; ties go to the earlier game. Limit 1 to 50, default 10.
- **B5 Retention.** Game results older than 30 days are deleted when a game is recorded and when an operator runs `purge`.
- **B6 Panel.** The home panel shows the top score as its metric and up to three leaders, with a link to play.
- **B7 Chat and CLI.** The chat may read the leaderboard (`bag-check__leaderboard`); it cannot record or delete results. The CLI has `leaderboard` and `purge`; only `leaderboard` is on the chat allowlist.
- **B8 Safe page.** The page renders all server text with `textContent`, sends unsafe requests through the shared kit (`X-Sandbox-Request: 1`), and loads no scripts, styles, or fonts from other hosts: three.js is vendored under the agent's `ui/vendor/`.

## Personal data

Kept: the sandbox username of each player and their game results (score, counts, single-energy flag, time). Purpose: the team leaderboard. Retention: 30 days, then deleted (B5). Nothing else about the player is stored.

## Acceptance criteria

1. A signed-in user can play a full game in a browser, and the result appears on the leaderboard under their username.
2. Results with out-of-range values are refused; a client-supplied username is ignored.
3. The leaderboard shows one row per user, best score first.
4. Results older than 30 days are gone after a new result is recorded or after `purge`.
5. The page loads no third-party resources and passes the static safety checks.
6. The full test suite passes offline.
