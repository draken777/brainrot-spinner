--!strict
-- The Fusion Machine: 2 of the same brainrot with the same mutation become 1 with the next
-- mutation up (Normal -> Gold -> ... -> Rainbow). Copies are taken from the inventory first, then
-- from pedestals; if a pedestal was used, the result goes back on it. It also does character
-- fusion: two brainrots (plus a fee) become their fused Divine brainrot (Brainrots/Divine).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Brainrots = require(ReplicatedStorage.Shared.Config.Brainrots)
local Economy = require(ReplicatedStorage.Shared.Economy)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)
local Notify = require(script.Parent.Parent.Util.Notify)
local RateLimit = require(script.Parent.Parent.Util.RateLimit)
local FusionBuilder = require(script.Parent.Parent.World.FusionBuilder)
local BrainrotService = require(script.Parent.BrainrotService)
local CashService = require(script.Parent.CashService)
local DataService = require(script.Parent.DataService)

local FusionService = {}

local canFuse = RateLimit.new(0.5)

local function onFuse(player: Player, key: unknown)
	if typeof(key) ~= "string" or not canFuse(player) then
		return
	end
	local data = DataService.get(player)
	local id, variant = Variants.parse(key)
	local nextVariant = Variants.nextOf(variant)
	if not data or not Brainrots.byId[id] or not Variants.byId[variant] or not nextVariant then
		return
	end

	local inventoryIndexes, slots = {}, {}
	for index, unit in data.inventory do
		if unit == key then
			table.insert(inventoryIndexes, index)
		end
	end
	for slot, unit in data.placed do
		if unit == key then
			table.insert(slots, slot)
		end
	end
	local needed = Settings.FusionCount
	if #inventoryIndexes + #slots < needed then
		Notify.send(player, `You need {needed} {BrainrotService.unitName(key)} to fuse.`, "error")
		return
	end
	local fromInventory = math.min(#inventoryIndexes, needed)
	if fromInventory == 0 and #data.inventory >= Settings.InventoryLimit then
		Notify.send(player, "Your inventory is full! Make some room first.", "error")
		return
	end

	-- Highest indexes first, so removing one doesn't shift the next.
	for i = #inventoryIndexes, #inventoryIndexes - fromInventory + 1, -1 do
		table.remove(data.inventory, inventoryIndexes[i])
	end
	local freedSlot = nil
	for i = 1, needed - fromInventory do
		data.placed[slots[i]] = nil
		freedSlot = freedSlot or slots[i]
	end

	local result = BrainrotService.grant(player, id, nextVariant)
	if result and freedSlot then
		table.remove(data.inventory) -- grant added it at the end
		data.placed[freedSlot] = result
	end
	DataService.markChanged(player)
	BrainrotService.render(player)
	if result then
		Notify.send(
			player,
			`Fused {needed} {BrainrotService.unitName(key)} into a {BrainrotService.unitName(result)}!`,
			"reward"
		)
	end
end

-- Character fusion: one of each half of a Divine brainrot (any mutation) plus a cash fee become
-- the fused brainrot. Opens at the same rebirth as its Rebirth Dice.
local function onFuseRecipe(player: Player, id: unknown)
	if typeof(id) ~= "string" or not canFuse(player) then
		return
	end
	local data = DataService.get(player)
	local def = Brainrots.byId[id]
	if not data or not def or not def.fusionOf then
		return
	end
	if data.rebirths < (def.rebirth or 0) then
		Notify.send(player, `{def.displayName} opens at Rebirth {def.rebirth}.`, "error")
		return
	end
	-- Find one of each half: the weakest copy, from the inventory first.
	local picks: { { inventory: number?, slot: string? } } = {}
	for _, half in def.fusionOf do
		local best: { inventory: number?, slot: string? }? = nil
		local bestIncome = math.huge
		for index, unit in data.inventory do
			if Variants.parse(unit) == half and Economy.unitIncome(unit) < bestIncome then
				best, bestIncome = { inventory = index }, Economy.unitIncome(unit)
			end
		end
		if not best then
			for slot, unit in data.placed do
				if Variants.parse(unit) == half and Economy.unitIncome(unit) < bestIncome then
					best, bestIncome = { slot = slot }, Economy.unitIncome(unit)
				end
			end
		end
		if not best then
			Notify.send(
				player,
				`You need a {Brainrots.byId[half].displayName} to make {def.displayName}.`,
				"error"
			)
			return
		end
		table.insert(picks, best)
	end
	local fromInventory = picks[1].inventory ~= nil or picks[2].inventory ~= nil
	if not fromInventory and #data.inventory >= Settings.InventoryLimit then
		Notify.send(player, "Your inventory is full! Make some room first.", "error")
		return
	end
	local fee = def.price * Settings.FusionRecipeFee
	if not CashService.trySpend(player, fee) then
		Notify.send(player, `You need {Format.money(fee)} to fuse {def.displayName}.`, "error")
		return
	end
	local freedSlot: string? = nil
	local indexes = {}
	for _, pick in picks do
		if pick.inventory then
			table.insert(indexes, pick.inventory)
		elseif pick.slot then
			data.placed[pick.slot] = nil
			freedSlot = freedSlot or pick.slot
		end
	end
	table.sort(indexes, function(a, b)
		return a > b
	end)
	for _, index in indexes do
		table.remove(data.inventory, index)
	end
	local result = BrainrotService.grant(player, id)
	if result and freedSlot then
		table.remove(data.inventory)
		data.placed[freedSlot] = result
	end
	BrainrotService.changed(player)
	if result then
		Notify.send(player, `You fused {def.displayName}!`, "reward")
	end
end

function FusionService.start()
	FusionBuilder.build(workspace)
	Net.event("Fuse").OnServerEvent:Connect(onFuse)
	Net.event("FuseRecipe").OnServerEvent:Connect(onFuseRecipe)
end

return FusionService
