--!strict
-- The brainrot Tools in a player's hotbar and hand (World/UnitTool). The hotbar shows the dice
-- first, then up to Settings.HotbarUnits inventory brainrots, newest first. Tools only stand for
-- brainrots still in the inventory: one that is sold, placed, traded, stolen or fused loses its
-- Tool, even from the player's hand.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local UnitTool = require(script.Parent.UnitTool)

local HotbarTools = {}

-- Calls fn for every brainrot Tool the player has, held one first.
local function eachTool(player: Player, fn: (Tool, string) -> ())
	for _, container in { player.Character, player:FindFirstChildOfClass("Backpack") } do
		if container then
			for _, child in container:GetChildren() do
				local key = child:IsA("Tool") and child:GetAttribute("UnitKey")
				if typeof(key) == "string" then
					fn(child :: Tool, key)
				end
			end
		end
	end
end

local function countKeys(inventory: { string }): { [string]: number }
	local counts: { [string]: number } = {}
	for _, key in inventory do
		counts[key] = (counts[key] or 0) + 1
	end
	return counts
end

function HotbarTools.dropAll(player: Player)
	eachTool(player, function(tool)
		tool:Destroy()
	end)
end

-- Removes Tools of brainrots that are no longer in the inventory.
function HotbarTools.sync(player: Player, inventory: { string })
	local left = countKeys(inventory)
	eachTool(player, function(tool, key)
		if (left[key] or 0) > 0 then
			left[key] -= 1
		else
			tool:Destroy()
		end
	end)
end

-- Adds Tools for inventory brainrots (newest first) until the hotbar holds HotbarUnits of them.
function HotbarTools.refill(player: Player, inventory: { string }, nameOf: (string) -> string)
	local backpack = player:FindFirstChildOfClass("Backpack")
	if not backpack or not player.Character then
		return
	end
	local have: { [string]: number } = {}
	local total = 0
	eachTool(player, function(_, key)
		have[key] = (have[key] or 0) + 1
		total += 1
	end)
	for i = #inventory, 1, -1 do
		if total >= Settings.HotbarUnits then
			break
		end
		local key = inventory[i]
		if (have[key] or 0) > 0 then
			have[key] -= 1
		else
			local tool = UnitTool.build(key, nameOf(key))
			if tool then
				tool.Parent = backpack
				total += 1
			end
		end
	end
end

return HotbarTools
