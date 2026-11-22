--!strict
-- Builds the Tool a player holds while carrying a brainrot from their inventory to a pedestal:
-- a small copy of the brainrot welded together, with the unit key it stands for.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BrainrotModel = require(ReplicatedStorage.Shared.Models.BrainrotModel)
local Economy = require(ReplicatedStorage.Shared.Economy)

local HELD_SCALE = 0.45

local function build(key: string, name: string): Tool?
	local def, variant = Economy.unit(key)
	if not def then
		return nil
	end
	local model = BrainrotModel.buildPreview(def, variant)
	model:ScaleTo(HELD_SCALE)

	local tool = Instance.new("Tool")
	tool.Name = name
	tool.ToolTip = "Walk to an empty pedestal on your base to place it"
	tool.CanBeDropped = false
	tool.RequiresHandle = true
	tool:SetAttribute("UnitKey", key)

	local handle = model.PrimaryPart :: BasePart
	handle.Name = "Handle"
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			descendant.Anchored = false
			descendant.CanCollide = false
			descendant.Massless = true
			if descendant ~= handle then
				local weld = Instance.new("WeldConstraint")
				weld.Part0 = handle
				weld.Part1 = descendant
				weld.Parent = descendant
			end
		end
	end
	for _, child in model:GetChildren() do
		child.Parent = tool
	end
	model:Destroy()
	-- Hold it out in front, at chest height.
	tool.Grip = CFrame.new(0, -0.5, 1)
	return tool
end

return { build = build }
