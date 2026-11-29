--!strict
-- Runs the server-wide luck events from Config/LuckEvents: picks one now and then, boosts its
-- variant's chance in DiceService, and tells clients through ReplicatedStorage attributes
-- ("LuckEvent" = variant id, "LuckEventEnds" = server time it ends) so they can show it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LuckEvents = require(ReplicatedStorage.Shared.Config.LuckEvents)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)
local Notify = require(script.Parent.Parent.Util.Notify)
local DiceService = require(script.Parent.DiceService)

local EventService = {}

local random = Random.new()
local runId = 0

local function stop(id: number)
	if id ~= runId then
		return -- a newer event already replaced this one
	end
	table.clear(DiceService.variantBoosts)
	ReplicatedStorage:SetAttribute("LuckEvent", nil)
	ReplicatedStorage:SetAttribute("LuckEventEnds", nil)
end

-- Starts an event now (replacing any running one). Returns false for an unknown variant.
function EventService.begin(variant: string): boolean
	local def = LuckEvents.byVariant[variant]
	if not def then
		return false
	end
	runId += 1
	local id = runId
	table.clear(DiceService.variantBoosts)
	DiceService.variantBoosts[variant] = def.multiplier
	ReplicatedStorage:SetAttribute("LuckEvent", variant)
	ReplicatedStorage:SetAttribute(
		"LuckEventEnds",
		workspace:GetServerTimeNow() + LuckEvents.DurationSeconds
	)
	for _, player in Players:GetPlayers() do
		Notify.send(
			player,
			`{def.displayName} event! {Variants.byId[variant].displayName} chance x{def.multiplier} for 2 minutes!`,
			"reward"
		)
	end
	task.delay(LuckEvents.DurationSeconds, stop, id)
	return true
end

function EventService.start()
	task.spawn(function()
		while true do
			task.wait(random:NextInteger(LuckEvents.GapSeconds.min, LuckEvents.GapSeconds.max))
			local def = LuckEvents.list[random:NextInteger(1, #LuckEvents.list)]
			EventService.begin(def.variant)
			task.wait(LuckEvents.DurationSeconds)
		end
	end)
end

return EventService
