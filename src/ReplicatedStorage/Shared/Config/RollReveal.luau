--!strict
-- Tuning for the roll animation (RollRevealController). Client-only visuals: nothing here changes
-- odds, timing on the server, or rewards.
local Rarities = require(script.Parent.Rarities)

-- How the result lands, per rarity. Rarer = stronger and longer.
export type LandingStyle = {
	flash: number, -- screen flash opacity at its peak, 0 = no flash
	flashTime: number, -- seconds to fade out
	zoom: number, -- the result pops in this much smaller (0.3 = from 70%), then springs to full size
	zoomTime: number,
	ringScale: number, -- the glow rings burst out to this size, then settle back
	ringTime: number, -- seconds for the whole burst, out and back
	volume: number, -- landing sound (purchase / reward / bigWin, picked by rarity)
	pitch: number, -- below 1 sounds heavier
	hold: number, -- seconds the result stays up after landing
	confetti: number, -- confetti pieces falling from the top, 0 = none
	sparkles: number, -- light sparkles bursting out from the result, 0 = none
}

-- Holds stay close to 2.5 s so Auto and Speed Boost rolls still cut each other off the same way.
local Landing: { [Rarities.Rarity]: LandingStyle } = {
	Common = {
		flash = 0,
		flashTime = 0,
		zoom = 0.12,
		zoomTime = 0.25,
		ringScale = 1.08,
		ringTime = 0.3,
		volume = 0.45,
		pitch = 1.1,
		hold = 2.3,
		confetti = 0,
		sparkles = 0,
	},
	Rare = {
		flash = 0.2,
		flashTime = 0.3,
		zoom = 0.2,
		zoomTime = 0.3,
		ringScale = 1.15,
		ringTime = 0.4,
		volume = 0.55,
		pitch = 1.0,
		hold = 2.35,
		confetti = 0,
		sparkles = 0,
	},
	Epic = {
		flash = 0.4,
		flashTime = 0.45,
		zoom = 0.3,
		zoomTime = 0.4,
		ringScale = 1.25,
		ringTime = 0.5,
		volume = 0.6,
		pitch = 1.0,
		hold = 2.45,
		confetti = 0,
		sparkles = 12,
	},
	Legendary = {
		flash = 0.55,
		flashTime = 0.6,
		zoom = 0.38,
		zoomTime = 0.45,
		ringScale = 1.35,
		ringTime = 0.6,
		volume = 0.65,
		pitch = 1.0,
		hold = 2.55,
		confetti = 40,
		sparkles = 18,
	},
	Mythic = {
		flash = 0.65,
		flashTime = 0.7,
		zoom = 0.44,
		zoomTime = 0.5,
		ringScale = 1.45,
		ringTime = 0.7,
		volume = 0.75,
		pitch = 0.95,
		hold = 2.65,
		confetti = 50,
		sparkles = 24,
	},
	Secret = {
		flash = 0.75,
		flashTime = 0.8,
		zoom = 0.5,
		zoomTime = 0.55,
		ringScale = 1.55,
		ringTime = 0.8,
		volume = 0.85,
		pitch = 0.9,
		hold = 2.75,
		confetti = 70,
		sparkles = 30,
	},
	Divine = {
		flash = 0.85,
		flashTime = 0.9,
		zoom = 0.55,
		zoomTime = 0.6,
		ringScale = 1.65,
		ringTime = 0.9,
		volume = 0.95,
		pitch = 0.85,
		hold = 2.85,
		confetti = 80,
		sparkles = 36,
	},
}

for rarity in Rarities do
	assert(Landing[rarity], `RollReveal.Landing is missing rarity {rarity}`)
	table.freeze(Landing[rarity])
end

return table.freeze({
	-- The spin before the result lands. Ticks start fast and ease out: each wait grows along a curve
	-- from `firstTick` to `lastTick`, then the whole schedule is scaled to last exactly `seconds`.
	Spin = table.freeze({
		seconds = 2.8,
		firstTick = 0.05,
		lastTick = 0.45,
		curve = 2.5, -- higher = stays fast longer, then brakes harder at the end
		pitchFrom = 0.9, -- tick sound pitch on the first switch...
		pitchTo = 1.35, -- ...rising to this on the last one
		tickVolume = 0.5,
		rollVolume = 0.8,
	}),
	Landing = table.freeze(Landing),
	-- Screens this short or narrower (in pixels) count as small, like phones held sideways...
	smallScreen = 500,
	-- ...and get this share of the confetti and sparkles. Effects also caps each burst.
	smallScreenPieces = 0.6,
})
