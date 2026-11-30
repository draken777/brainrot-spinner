--!strict
-- What the roll animation shows, without any UI: the spin's tick schedule, which brainrot each
-- tick shows, the "1 in N" odds text and how a result lands. Used by RollRevealController.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Brainrots = require(ReplicatedStorage.Shared.Config.Brainrots)
local Dice = require(ReplicatedStorage.Shared.Config.Dice)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Rarities = require(ReplicatedStorage.Shared.Config.Rarities)
local RollReveal = require(ReplicatedStorage.Shared.Config.RollReveal)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)

local RollRules = {}

-- How long each spin frame stays up: an ease-out curve from firstTick to lastTick, with as many
-- ticks as fit, scaled to fill the spin exactly. Built once; it never changes.
RollRules.ticks = (function(): { number }
	local spin = RollReveal.Spin
	local function build(count: number): ({ number }, number)
		local ticks, total = {}, 0
		for i = 1, count do
			local t = if count > 1 then (i - 1) / (count - 1) else 1
			local wait = spin.firstTick + (spin.lastTick - spin.firstTick) * t ^ spin.curve
			ticks[i] = wait
			total += wait
		end
		return ticks, total
	end
	local count = 2
	while true do
		local _, longer = build(count + 1)
		if longer > spin.seconds then
			break
		end
		count += 1
	end
	local ticks, total = build(count)
	for i, wait in ticks do
		ticks[i] = wait * spin.seconds / total
	end
	return table.freeze(ticks)
end)()

-- A random brainrot from the dice for spin frame `index`: never the one just shown, and the last
-- frame is never the result, so every tick visibly switches and the landing reads as a change.
function RollRules.pick(
	dice: Dice.DiceDef,
	index: number,
	previous: string?,
	result: string
): string
	local avoidResult = index == #RollRules.ticks
	local choices = {}
	for _, id in dice.pool do
		if id ~= previous and not (avoidResult and id == result) then
			table.insert(choices, id)
		end
	end
	if #choices == 0 then
		return dice.pool[math.random(1, #dice.pool)] -- a one-brainrot dice: nothing else to show
	end
	return choices[math.random(1, #choices)]
end

-- Chance of one particular brainrot (and variant) from this dice, as "1 in N" (base odds,
-- before luck).
function RollRules.oneIn(
	dice: Dice.DiceDef,
	def: Brainrots.BrainrotDef,
	variant: Variants.VariantDef?
): string
	local sameRarity = 0
	for _, id in dice.pool do
		if Brainrots.byId[id].rarity == def.rarity then
			sameRarity += 1
		end
	end
	local percent = (dice.weights[def.rarity] or 0) / math.max(sameRarity, 1)
	if variant and variant.id ~= Variants.NORMAL then
		percent *= variant.chance / 100
	end
	return `1 in {Format.formatNumber(math.max(1, math.floor(100 / percent + 0.5)))}`
end

-- How the result lands. A variant counts as at least Rare, and a rare one (2.5% or less) as at
-- least Legendary, so special colors always get a flash.
function RollRules.landing(
	def: Brainrots.BrainrotDef,
	variant: Variants.VariantDef
): RollReveal.LandingStyle
	local floor = if variant.id == Variants.NORMAL then 1 elseif variant.chance <= 2.5 then 4 else 2
	if Rarities[def.rarity].order < floor then
		for rarity, info in Rarities do
			if info.order == floor then
				return RollReveal.Landing[rarity]
			end
		end
	end
	return RollReveal.Landing[def.rarity]
end

return RollRules
