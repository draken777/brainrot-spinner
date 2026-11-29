--!strict
-- The elevators between a base's floors (World/PlotBuilder). A floor above the first opens once
-- the base's owner has rebirthed enough to unlock its first pedestal; until then the elevator
-- says when it opens. Visitors can ride it too.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Economy = require(ReplicatedStorage.Shared.Economy)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Notify = require(script.Parent.Parent.Util.Notify)
local DataService = require(script.Parent.DataService)
local PlotService = require(script.Parent.PlotService)

local FloorService = {}

-- The rebirth that opens this floor's first pedestal.
local function rebirthFor(floor: number): number
	return Economy.rebirthForSlot((floor - 1) * Settings.SlotsPerFloor + 1)
end

function FloorService.start()
	for _, plot in PlotService.allPlots() do
		for _, elevator in plot.elevators do
			local floor = elevator:GetAttribute("Floor") :: number
			for _, prompt in elevator:GetChildren() do
				if prompt:IsA("ProximityPrompt") then
					local target = if prompt.Name == "Up" then floor + 1 else floor - 1
					prompt.Triggered:Connect(function(player: Player)
						local owner = plot.owner
						local data = owner and DataService.get(owner)
						local open = if data then Economy.slotCount(data) else 0
						if target > 1 and open <= (target - 1) * Settings.SlotsPerFloor then
							Notify.send(
								player,
								`Floor {target} opens at Rebirth {rebirthFor(target)}.`,
								"error"
							)
							return
						end
						local character = player.Character
						if character and plot.floorSpawns[target] then
							character:PivotTo(plot.floorSpawns[target])
						end
					end)
				end
			end
		end
	end
end

return FloorService
