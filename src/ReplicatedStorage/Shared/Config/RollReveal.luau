--!strict
-- Tuning for the roll animation (RollRevealController). Client-only visuals: nothing here changes
-- odds, timing on the server, or rewards.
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
})
