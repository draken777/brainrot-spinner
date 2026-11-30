--!strict
-- Shop, Base and Fusion buttons at the top of the screen (teleports), and opening a stall's menu when its prompt is used.
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme

local ShopController = {}

local teleport = Net.event("Teleport")

function ShopController.start()
	UIController.addTopButton("Shop", Theme.Green, function()
		teleport:FireServer("shop")
	end)
	UIController.addTopButton("Base", Theme.Teal, function()
		teleport:FireServer("base")
	end)
	UIController.addTopButton("Fusion", Theme.Purple, function()
		teleport:FireServer("fusion")
	end)

	-- Market stall prompts carry the name of the menu they open.
	ProximityPromptService.PromptTriggered:Connect(function(prompt: ProximityPrompt)
		local panel = prompt:GetAttribute("OpenPanel")
		if type(panel) == "string" then
			UIController.open(panel)
		end
	end)
end

return ShopController
