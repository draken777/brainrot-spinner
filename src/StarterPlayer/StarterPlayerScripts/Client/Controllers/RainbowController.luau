--!strict
-- Rainbow brainrots slowly cycle through the real rainbow colors. BrainrotModel tags their parts
-- and gives each one an offset, so different parts show different colors at the same time.
-- Only the color on this client changes; the server's parts stay as they were built.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local BrainrotModel = require(ReplicatedStorage.Shared.Models.BrainrotModel)

local CYCLE = 3 -- seconds for one trip around the rainbow
local MAX_DISTANCE = 200 -- parts in the world farther than this from the camera aren't recolored

-- Tagged parts and their color offsets, kept up to date by tag signals instead of listing every
-- tagged part each frame.
local parts: { [BasePart]: number } = {}

local function track(instance: Instance)
	if instance:IsA("BasePart") then
		local offset = instance:GetAttribute("RainbowOffset")
		parts[instance] = if typeof(offset) == "number" then offset else 0
	end
end

local function start()
	local tag = BrainrotModel.RAINBOW_TAG
	CollectionService:GetInstanceAddedSignal(tag):Connect(track)
	CollectionService:GetInstanceRemovedSignal(tag):Connect(function(instance: Instance)
		parts[instance :: BasePart] = nil
	end)
	for _, instance in CollectionService:GetTagged(tag) do
		track(instance)
	end

	RunService.RenderStepped:Connect(function()
		local t = os.clock() / CYCLE
		local cameraPosition = workspace.CurrentCamera.CFrame.Position
		for part, shift in parts do
			-- Parts in the world only when near; ones in a ViewportFrame (cards, reveals) always.
			local inWorld = part:IsDescendantOf(workspace)
			if not inWorld or (part.Position - cameraPosition).Magnitude < MAX_DISTANCE then
				part.Color = Color3.fromHSV((t + shift) % 1, 1, 1)
			end
		end
	end)
end

return { start = start }
