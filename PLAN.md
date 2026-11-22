# Brainrot Spinner: Build Plan (for Claude Code)

A Roblox tycoon where players buy "brainrot" characters that generate cash, upgrade their plot, rebirth, and show off a collection.

> **How to use this file:** Put it in the project root as `PLAN.md`. Tell Claude Code: *"Read PLAN.md and complete the next unchecked task. Stop after each phase so I can test in Studio."* Tick boxes as you go.

---

## 0. Ground rules for Claude Code

- **Language:** Luau only. Use `--!strict` at the top of every script.
- **Structure:** Rojo project. Never put game logic in loose Studio scripts; everything lives in `src/` and syncs into Studio.
- **Server is the authority.** Cash, purchases, and saving happen on the server. The client only displays and sends requests (via RemoteEvents). Never trust values sent from the client.
- **Data-driven.** All characters, upgrades, and prices live in config modules, not hard-coded in logic. Adding a new brainrot should mean adding one table entry.
- **Small modules.** One responsibility per file. No file over ~300 lines.
- **After every phase:** list what to test in Studio, and what could break.
- Ask before adding any paid feature (Robux products, gamepasses) or anything touching real money.

---

## 1. Project setup

- [ ] Install **Rojo** (VS Code extension + Studio plugin) and create `default.project.json`.
- [ ] Folder layout:

```
src/
  ReplicatedStorage/
    Shared/
      Config/
        Brainrots.luau      -- all character definitions
        Upgrades.luau       -- plot and income upgrades
        Rebirth.luau        -- rebirth costs and multipliers
        Settings.luau       -- tuning numbers (tick rate, starting cash...)
      Util/
        Format.luau         -- 1.5K / 2.3M number formatting
        Signal.luau
    Remotes/                -- RemoteEvents created at runtime
  ServerScriptService/
    Server/
      Main.server.luau      -- boots all services
      Services/
        DataService.luau
        PlotService.luau
        CashService.luau
        BrainrotService.luau
        ShopService.luau
        RebirthService.luau
        LeaderboardService.luau
  StarterPlayer/
    StarterPlayerScripts/
      Client/
        Main.client.luau
        Controllers/
          UIController.luau
          ShopController.luau
          EffectsController.luau
  StarterGui/                -- UI built in Studio, synced as .rbxm
```

- [ ] Add `.gitignore` and init git. Commit after every phase.

---

## 2. Core design (decide before coding)

| Item | Decision |
|---|---|
| Theme | Meme/"brainrot" characters, funny, low-poly, bright colors |
| Players per server | 6-8, each with their own plot |
| Core loop | Buy brainrot -> it earns cash/sec -> spend on better brainrots and plot upgrades -> rebirth |
| Currency | `Cash` (main). Later: `Gems` (premium/rare drops) |
| Rarity tiers | Common, Rare, Epic, Legendary, Mythic, Secret |
| Income model | Each brainrot has `incomePerSecond`; total income is the sum, multiplied by rebirth multiplier |

**Brainrot config example:**

```lua
-- Brainrots.luau
return {
    {
        id = "noob_blob",
        displayName = "Noob Blob",
        rarity = "Common",
        price = 100,
        incomePerSecond = 1,
        modelName = "NoobBlob",
    },
    -- add more here
}
```

> Use original or clearly generic character designs. Don't copy existing copyrighted characters or other games' assets.

---

## 3. Build phases

### Phase 1: Foundation
- [x] `Settings.luau` with starting cash, income tick (1s), max brainrots per plot.
- [x] `Main.server.luau` that loads services in order.
- [x] Players get a `leaderstats` folder with `Cash`.
- **Test:** join in Studio, see Cash on the leaderboard.

### Phase 2: Saving (do this early)
- [x] `DataService`: load on join, save on leave, autosave every 60s, save on `BindToClose`.
- [x] Use a versioned data template with default values and a migration step.
- [x] Retry failed DataStore calls; never overwrite data if loading failed.
- [x] Data: `cash`, `ownedBrainrots`, `upgrades`, `rebirths`, `playtime`.
- **Test:** earn cash, leave, rejoin, values persist. Test in a published place with API access enabled.

### Phase 3: Plots
- [x] Build N plot templates in Workspace (a base, a spawn point, empty slots for brainrots). Built from code in `World/PlotBuilder.luau`.
- [x] `PlotService`: assign a free plot on join, release on leave, teleport player to it.
- [x] Plot sign showing owner name.
- **Test:** two clients in a local server each get a different plot.

### Phase 4: Brainrots and income
- [x] `BrainrotService`: spawn a brainrot model in a plot slot when owned; remove on sell.
- [x] `CashService`: every second, add `sum(incomePerSecond) * multipliers` to each player.
- [x] Each brainrot shows a floating "+$X/s" label and a collect pad or auto-collect.
- **Test:** buy a brainrot via a debug command, cash rises at the expected rate.

### Phase 5: Shop and buying
- [x] `ShopService`: validate purchase on the server (enough cash, free slot, valid id), deduct cash, grant brainrot.
- [x] Client shop UI built from `Brainrots.luau` automatically; buy button fires a RemoteEvent.
- [x] Add a conveyor or rotating stock system (brainrots appear over time, rarer ones less often).
- [x] Replaced the conveyor with rolls: 5 roll tiers sold at a market building (`Config/Rolls.luau`, `World/MarketBuilder.luau`); Shop button teleports there.
- **Test:** try buying with too little cash, with a fake id, and rapid double-clicks. The server must reject bad requests.

### Phase 6: Upgrades
- [x] More slots, income multiplier, faster conveyor, walk speed.
- [x] Prices scale with a formula (e.g. `base * 1.5 ^ level`), defined in `Upgrades.luau`.
- **Test:** each upgrade changes its stat and survives rejoin.

### Phase 7: Rebirth
- [x] Cost grows each rebirth. Rebirth resets cash, brainrots, and upgrades, but keeps rebirth count and gives a permanent income multiplier.
- [x] Confirmation UI so players don't rebirth by accident.
- **Test:** rebirth, check resets and multiplier, then rejoin.

### Phase 8: UI and juice
- [x] HUD: cash, income/sec, rebirths.
- [x] Number formatting (`1.5K`, `2.3M`), button tweens, purchase sounds, cash popups.
- [x] Mobile-friendly layout (check the emulator in Studio).

### Phase 9: Progression and retention
- [x] Rarity effects (glow, particles) for Epic and above.
- [x] Collection index ("seen / owned" per brainrot).
- [x] Daily reward, simple quests, global leaderboard (top cash or rebirths).
- [x] Offline earnings (capped, e.g. 1-2 hours of income).

### Phase 10: Monetization (only after the game is fun)
- [ ] Gamepasses: 2x cash, auto-collect, extra slots.
- [ ] Developer products: cash packs, instant rebirth skip.
- [ ] Always verify purchases server-side with `MarketplaceService`.

### Phase 11: Polish and launch
- [x] Anti-exploit pass: audit every RemoteEvent, add rate limits and type checks.
- [x] Performance: limit active particles and loops, check the MicroProfiler.
- [ ] Playtest with friends; fix the biggest drop-off point first.
- [ ] Game icon, thumbnails, description, and genre settings.
- [ ] Publish, then update weekly with new brainrots.

---

## 4. Security checklist (apply to every RemoteEvent)

- [x] Server validates argument **types** and **ranges**.
- [x] Server checks the player actually can do it (cash, ownership, cooldown).
- [x] No cash or stat values ever come from the client.
- [x] Per-player rate limiting on purchase and rebirth requests.

---

## 5. Testing routine (every phase)

1. Run the **Rojo sync** and start a Studio playtest with 2+ players.
2. Check the Output window for errors and warnings.
3. Try to break it: spam buttons, leave mid-action, rejoin.
4. Confirm data saves and loads.
5. Commit to git with a clear message.

---

## 6. Suggested first prompts for Claude Code

1. *"Set up the Rojo project structure from PLAN.md section 1 with empty module stubs."*
2. *"Implement Phase 1 and Phase 2. Explain how I test the saving."*
3. *"Implement Phase 3 and give me instructions for building the plot templates in Studio."*
4. *"Implement Phases 4 and 5 using `Brainrots.luau` with 5 example characters."*

---

## 7. Open questions (fill in before starting)

- Final game name: `__________`
- Art style (low-poly, cartoony, etc.): `__________`
- Number of starter brainrots: `__________`
- Target platform priority (mobile or PC): `__________`
