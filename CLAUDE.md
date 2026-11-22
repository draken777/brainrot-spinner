# Brainrot Spinner (Roblox, Luau, Rojo)

Read `PLAN.md` for the full build plan. Work one phase at a time and stop after each so the user can test in Studio.

## Rules
- Luau only. Start every file with `--!strict`.
- All game logic lives in `src/` (synced by Rojo). Never rely on scripts that exist only inside Studio.
- The **server is the authority**: cash, purchases, rebirths, saving. Clients only display and send requests.
- Validate every RemoteEvent on the server: argument types, ranges, ownership, cooldowns. Never accept cash or stat values from the client.
- Data-driven design: characters, upgrades and prices live in `Shared/Config/*`. Adding a brainrot = adding one table entry.
- One responsibility per module, keep files under ~300 lines.
- Use original or generic characters. Do not copy copyrighted characters or other games' assets.
- Ask before adding Robux products, gamepasses, or anything touching real money.

## Commands
- `rokit install` installs the pinned tools.
- `rojo serve` starts syncing to Studio (connect with the Rojo plugin).
- `rojo sourcemap default.project.json -o sourcemap.json` refreshes types for luau-lsp.
- `stylua src` formats, `selene src` lints.
- `wally install` installs packages into `Packages/`.
- `lune run <script>` runs plain-Luau logic tests outside Studio.

## Layout
- `src/ReplicatedStorage/Shared`: config, utilities (visible to client and server)
- `src/ServerScriptService/Server`: `Main.server.luau` plus `Services/*`
- `src/StarterPlayer/StarterPlayerScripts/Client`: `Main.client.luau` plus `Controllers/*`

## Workflow after every change
1. Run `stylua src` and `selene src`; fix warnings.
2. List what the user should test in Studio and what could break.
3. Suggest a git commit message.
