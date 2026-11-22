--!strict
-- Rainbow brainrots slowly cycle through the real rainbow colors. BrainrotModel tags their parts
-- and gives each one an offset, so different parts show different colors at the same time.
-- Only the color on this client changes; the server's parts stay as they were built.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local BrainrotModel = require(ReplicatedStorage.Shared.Models.BrainrotModel)

local CYCLE = 3 -- seconds for one trip around the rainbow

local function start()
	RunService.RenderStepped:Connect(function()
		local t = os.clock() / CYCLE
		for _, instance in CollectionService:GetTagged(BrainrotModel.RAINBOW_TAG) do
			local offset = instance:GetAttribute("RainbowOffset")
			local shift = if typeof(offset) == "number" then offset else 0
			if instance:IsA("BasePart") then
				instance.Color = Color3.fromHSV((t + shift) % 1, 1, 1)
			end
		end
	end)
end

return { start = start }
