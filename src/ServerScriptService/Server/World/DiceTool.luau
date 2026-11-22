--!strict
-- Builds the hotbar Tool for one kind of dice: a colored cube with white pips.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Dice = require(ReplicatedStorage.Shared.Config.Dice)

local SIZE = 1.3

-- One pip in the middle of each face.
local FACES = {
	Vector3.new(1, 0, 0),
	Vector3.new(-1, 0, 0),
	Vector3.new(0, 1, 0),
	Vector3.new(0, -1, 0),
	Vector3.new(0, 0, 1),
	Vector3.new(0, 0, -1),
}

local function build(def: Dice.DiceDef, count: number): Tool
	local tool = Instance.new("Tool")
	tool.Name = `{def.displayName} x{count}`
	tool.ToolTip = "Click to roll"
	tool.TextureId = def.image -- the dice picture in the hotbar
	tool.CanBeDropped = false
	tool:SetAttribute("DiceId", def.id)

	local handle = Instance.new("Part")
	handle.Name = "Handle"
	handle.Size = Vector3.one * SIZE
	handle.Color = def.color
	handle.Material = Enum.Material.SmoothPlastic
	handle.CanCollide = false
	handle.Massless = true
	handle.Parent = tool

	for _, face in FACES do
		local pip = Instance.new("Part")
		pip.Name = "Pip"
		pip.Shape = Enum.PartType.Ball
		pip.Size = Vector3.one * SIZE * 0.3
		pip.Color = Color3.new(1, 1, 1)
		pip.Material = Enum.Material.Neon
		pip.CanCollide = false
		pip.Massless = true
		pip.CFrame = handle.CFrame + face * SIZE * 0.45
		pip.Parent = tool

		local weld = Instance.new("WeldConstraint")
		weld.Part0 = handle
		weld.Part1 = pip
		weld.Parent = pip
	end
	return tool
end

return { build = build }
