--!strict
-- Saves the player's options (Config/PlayerSettings) when they change one in the menu.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local PlayerSettings = require(ReplicatedStorage.Shared.Config.PlayerSettings)
local DataTemplate = require(script.Parent.Parent.Data.DataTemplate)
local RateLimit = require(script.Parent.Parent.Util.RateLimit)
local DataService = require(script.Parent.DataService)

local SettingsService = {}

local canChange = RateLimit.new(0.05) -- only stops spam; normal clicking never hits it

function SettingsService.start()
	Net.event("SetSetting").OnServerEvent
		:Connect(function(player: Player, name: unknown, value: unknown)
			local option = if typeof(name) == "string" then PlayerSettings[name] else nil
			if not option or not DataTemplate.validSetting(option, value) then
				return
			end
			local data = DataService.get(player)
			if data and canChange(player) then
				data.settings[name :: string] = value :: any
				DataService.markChanged(player)
			end
		end)
end

return SettingsService
