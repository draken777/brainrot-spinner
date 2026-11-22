--!strict
-- After each spawn, points the camera at the player's slots instead of the lobby.
-- The server turns the character to face the slots; this swings the camera in behind it.
local Players = game:GetService("Players")

local CameraController = {}

local TELEPORT_WAIT = 0.6
local OFFSET = CFrame.new(0, 7, 16)

local function onCharacterAdded(character: Model)
	local root = character:WaitForChild("HumanoidRootPart", 5) :: BasePart?
	if not root then
		return
	end
	task.wait(TELEPORT_WAIT)
	local camera = workspace.CurrentCamera
	local behind = root.CFrame * OFFSET
	camera.CFrame = CFrame.lookAt(behind.Position, root.Position + Vector3.new(0, 2, 0))
end

function CameraController.start()
	local player = Players.LocalPlayer
	player.CharacterAdded:Connect(onCharacterAdded)
	if player.Character then
		task.spawn(onCharacterAdded, player.Character)
	end
end

return CameraController
