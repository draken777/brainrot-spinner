--!strict
-- Rebirth costs and reward. The first costs come from a player simulation: the 1st rebirth takes
-- about 20 minutes. From rebirth 4 on, the costs follow the Rebirth Dice (Config/Dice): a new,
-- much stronger dice opens every 2 rebirths, and each rebirth takes about 1.2x longer than the
-- one before when the player uses the best dice they have.
local Rebirth = {}

local COSTS = {
	65e3,
	3.6e6,
	215e6,
	260e9,
	3.5e12,
	12.5e12, -- rebirths 1-6
	1e14,
	1.5e14,
	1.4e15,
	2e15,
	1.7e16,
	2.4e16,
	2e17,
	2.7e17,
	3.6e17, -- rebirths 7-15
}
local GROWTH_AFTER = 1.35 -- each rebirth past the list costs this much more than the last

function Rebirth.costFor(rebirths: number): number
	local listed = COSTS[rebirths + 1]
	if listed then
		return listed
	end
	return math.floor(COSTS[#COSTS] * GROWTH_AFTER ^ (rebirths + 1 - #COSTS))
end

-- Luck from rebirths: +10% per rebirth, so every rebirth also helps rolls.
function Rebirth.luckFor(rebirths: number): number
	return (10 + rebirths) / 10
end

function Rebirth.multiplierFor(rebirths: number): number
	return 1 + rebirths * 0.25
end

return Rebirth
