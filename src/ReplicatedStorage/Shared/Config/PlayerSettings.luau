--!strict
-- Options each player can change from the menu. Saved with their data.
-- An option is either on/off (default is a boolean) or one of a list of choices.
export type Option = { default: boolean | string, choices: { string }? }

-- Rarities a player can pick as "this rare or better", plus Off.
local RARITY_CHOICES = { "Off", "Common", "Rare", "Epic", "Legendary", "Mythic", "Secret" }

return table.freeze({
	music = { default = true }, -- background music
	sounds = { default = true }, -- sound effects (clicks, rolls, rewards)
	autoSpin = { default = false }, -- keeps rolling the dice you're holding
	-- Lowest rarity that plays the fullscreen reveal.
	revealFrom = { default = "Epic", choices = RARITY_CHOICES },
	-- New rolls this rare or worse are sold right away (Normal color only, and never a new Index entry).
	autoSell = { default = "Off", choices = { "Off", "Common", "Rare", "Epic" } },
	-- Auto Skip pass owners can turn the roll animation back on.
	skipAnimation = { default = true },
} :: { [string]: Option })
