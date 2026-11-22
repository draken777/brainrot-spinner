--!strict
-- Shows the bar above the hotbar (the Auto and Hide buttons, see RollRevealController) only while
-- the player holds a dice, since both buttons are about rolling.
local Players = game:GetService("Players")

local UIController = require(script.Parent.UIController)

local DiceBarController = {}

local function holdsDice(character: Model): boolean
	for _, child in character:GetChildren() do
		if child:IsA("Tool") and child:GetAttribute("DiceId") ~= nil then
			return true
		end
	end
	return false
end

local function watch(character: Model)
	local bar = UIController.bottomBar()
	local function update()
		bar.Visible = holdsDice(character)
	end
	character.ChildAdded:Connect(update)
	character.ChildRemoved:Connect(update)
	update()
end

function DiceBarController.start()
	local player = Players.LocalPlayer
	UIController.bottomBar().Visible = false
	player.CharacterAdded:Connect(watch)
	if player.Character then
		watch(player.Character)
	end
end

return DiceBarController
