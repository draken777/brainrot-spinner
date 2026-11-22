--!strict
-- Daily quest counters. Kept apart from QuestService so any service can add progress
-- without requiring the service that pays rewards.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Rewards = require(ReplicatedStorage.Shared.Config.Rewards)
local DataTemplate = require(script.Parent.DataTemplate)

local QuestProgress = {}

-- Starts a fresh set of quests when the day changes.
function QuestProgress.ensureToday(data: DataTemplate.PlayerData)
	local today = Rewards.today()
	if data.quests.day ~= today then
		data.quests = { day = today, progress = {}, claimed = {} }
	end
end

-- Adds to every quest tracking `stat`. Returns whether any progress changed.
function QuestProgress.add(data: DataTemplate.PlayerData, stat: string, amount: number): boolean
	QuestProgress.ensureToday(data)
	local changed = false
	for _, def in Rewards.Quests do
		if def.stat == stat then
			local current = data.quests.progress[def.id] or 0
			if current < def.target then
				data.quests.progress[def.id] = math.min(def.target, current + amount)
				changed = true
			end
		end
	end
	return changed
end

return QuestProgress
