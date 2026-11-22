--!strict
-- Keyboard shortcuts for menus (PC players). Tab opens and closes the Inventory.
local UserInputService = game:GetService("UserInputService")

local UIController = require(script.Parent.UIController)

local KeybindController = {}

-- Key = menu (UIController panel name) it opens and closes.
local KEYS: { [Enum.KeyCode]: string } = {
	[Enum.KeyCode.Tab] = "Inventory",
}

function KeybindController.start()
	UserInputService.InputBegan:Connect(function(input: InputObject)
		-- Roblox marks Tab as "processed" (it also toggles the player list), so that flag can't be
		-- used here; skip only while the player is typing in chat or a text box.
		local menu = KEYS[input.KeyCode]
		if menu and not UserInputService:GetFocusedTextBox() then
			UIController.toggle(menu)
		end
	end)
end

return KeybindController
