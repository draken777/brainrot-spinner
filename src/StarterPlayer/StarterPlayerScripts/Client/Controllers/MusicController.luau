--!strict
-- Background music: a shuffled loop of the tracks in Config/Audio. The Settings menu has saved
-- on/off buttons for the music and for sound effects.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")

local Audio = require(ReplicatedStorage.Shared.Config.Audio)
local Components = require(script.Parent.Parent.Ui.Components)
local SettingsController = require(script.Parent.SettingsController)

local MusicController = {}

local sound: Sound

local function shuffled(list: { string }): { string }
	local copy = table.clone(list)
	for i = #copy, 2, -1 do
		local j = math.random(1, i)
		copy[i], copy[j] = copy[j], copy[i]
	end
	return copy
end

local function playLoop()
	while true do
		for _, id in shuffled(Audio.Music) do
			sound.SoundId = id
			-- Skip a track that won't load, instead of waiting forever for it to end.
			local waited = 0
			while not sound.IsLoaded and waited < 10 do
				waited += task.wait(0.5)
			end
			if sound.IsLoaded then
				sound:Play()
				sound.Ended:Wait()
			end
		end
	end
end

local function applyVolume()
	sound.Volume = if SettingsController.get("music") then Audio.MusicVolume else 0
	Components.soundsOn = SettingsController.get("sounds") == true
end

function MusicController.start()
	sound = Instance.new("Sound")
	sound.Name = "Music"
	sound.Parent = SoundService
	applyVolume()

	SettingsController.addToPanel("music", "Music", Components.Theme.Teal, "Background music")
	SettingsController.addToPanel(
		"sounds",
		"Sound Effects",
		Components.Theme.Teal,
		"Clicks, rolls and reward sounds"
	)
	SettingsController.changed:Connect(function(name: string)
		if name == "music" or name == "sounds" then
			applyVolume()
		end
	end)
	task.spawn(playLoop)
end

return MusicController
