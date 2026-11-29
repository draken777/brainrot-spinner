# Mafia Role Distributor: Roadmap

A web-based role distribution platform for Mafia-style party games. One person hosts a room, everyone else joins from their own phone with a 4-letter code, and each player privately sees their role. Pixel-art look, no audio.

## Goals
- Host creates a room; players join with a 4-letter code and a username.
- Host controls: kick players, edit settings, edit roles, start the game.
- Fully customizable roles (add, remove, rename, edit description).
- Role cards stay private: tap to reveal, tap again to hide.
- Pixel-art UI, mobile-first, no audio.

## Non-goals (v1)
- No voting, night/day phases, or in-game moderation logic. This tool only distributes roles.
- No accounts, no database, no chat.
- No audio of any kind.

## Stack
- Server: Node.js + TypeScript + Socket.IO. Room state in memory.
- Client: Vite + TypeScript (plain DOM or Svelte).
- Shared: a `shared/` folder holding types for roles, rooms and socket events.
- Styling: CSS only. Font "Press Start 2P", `image-rendering: pixelated`, chunky borders.
- Deploy: any host with WebSocket support (Render, Railway, Fly.io).

## Core design decisions
1. **Role secrecy is server-enforced.** The server sends each player only their own role. No payload ever contains another player's role, including the host's view.
2. **Rejoin support.** Each player gets a session token stored in localStorage; reconnecting restores their seat and role.
3. **Room codes.** 4 letters, excluding look-alikes (O, I, L). Check for collisions. Expire idle rooms.
4. **Assignment.** Expand the role list into one slot per player, fill the remainder with Villagers, shuffle (Fisher-Yates), assign. Block start if roles exceed players.
5. **Reveal.** Tap to show, tap to hide, auto-hide after a few seconds as a safety net.
6. **Server is the source of truth.** The client only renders state and sends intents. The server validates that every host action comes from the host.

## Default roles
| Role | Required | Notes |
|------|----------|-------|
| Mafia | Yes | Count scales with player count |
| Villager | Yes | Fills all remaining slots |
| Sheriff | No | |
| Doctor | No | |
| Maniac | No | |
| Kamikaze | No | |
| Police | No | |

Each role has: id, name, description, team/colour tag, enabled flag, count, and `isDefault`. Defaults can be edited but Mafia and Villager cannot be disabled or deleted. Custom roles can be added and deleted.

## Phases

### Phase 0: Setup
- [ ] Init repo, TypeScript config, client/server/shared layout
- [ ] Dev script that runs client and server together
- [ ] Shared types: `Role`, `Player`, `Room`, `Settings`, socket event names

### Phase 1: Rooms and lobby
- [ ] Create room (host) and generate code
- [ ] Join room with code + username; validate and reject duplicate or empty names
- [ ] Live player list for everyone
- [ ] Host can kick a player (kicked client returns to the home screen)
- [ ] Player can leave
- [ ] Host disconnect handling (grace period, then transfer host or close room)
- [ ] Session token and rejoin on refresh
- [ ] Idle room cleanup

### Phase 2: Roles and settings
- [ ] Default role set with presets scaled to player count
- [ ] Toggle optional roles and set per-role counts
- [ ] Edit role name and description
- [ ] Add and delete custom roles
- [ ] Live validation: total roles vs. player count, at least one Mafia, and so on
- [ ] Settings sync to all clients in real time (host edits, others see a read-only summary of enabled roles but not counts per hidden info, if the host chooses to hide it)

### Phase 3: Game flow
- [ ] Host starts the game; the server assigns roles
- [ ] Each player receives only their own role
- [ ] Role card: tap to reveal, tap again to hide, auto-hide timer
- [ ] Host can end the game and return to the lobby, or reshuffle with the same settings
- [ ] Late join and mid-game leave handling

### Phase 4: Pixel UI polish
- [ ] Pixel theme: palette, font, bordered panels, button press states
- [ ] Role icons drawn in CSS or inline SVG pixel art
- [ ] Mobile-first layout, large tap targets
- [ ] Card flip animation (CSS only)
- [ ] Empty, loading, error and disconnected states

### Phase 5: Hardening and deploy
- [ ] Sanitize names and role text (length limits, no HTML injection)
- [ ] Rate-limit joins and room creation
- [ ] Basic tests for assignment logic and room lifecycle
- [ ] Deploy, set the WebSocket URL by env var, and smoke test with several real phones

## Later ideas
- Optional moderator mode: host does not receive a role.
- Save and load custom role sets (localStorage).
- Role images or colours per role.
- Multiple languages.

## Open questions
- Does the host also play (receive a role), or only moderate? Make it a setting.
- Are Sheriff and Police intended as separate roles with different rules? Descriptions should make the difference clear.
- Should players see the list of roles in play (without counts or owners)?
- Expected group size range (affects presets and limits).
