--!strict
-- The two round buttons above the hotbar for the roll popup (RollRevealController builds them):
-- AUTO (keep rolling the dice you hold) and HIDE (show results as a short message instead).
-- Not a controller of its own: Main doesn't start it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Icons = require(ReplicatedStorage.Shared.Config.Icons)
local State = require(script.Parent.Parent.State)
local Components = require(script.Parent.Parent.Ui.Components)
local SettingsController = require(script.Parent.SettingsController)
local UIController = require(script.Parent.UIController)

local create, label = Components.create, Components.label

local OFF_COLOR = Color3.fromRGB(35, 28, 55)

local RollButtons = {}

-- A big round dark button with an icon and a word under it, for the bar above the hotbar.
local function roundButton(
	name: string,
	icon: string,
	order: number,
	onClick: () -> ()
): (TextButton, TextLabel)
	local button = Components.button({
		Name = name,
		Text = "",
		Color = OFF_COLOR,
		Size = UDim2.fromOffset(76, 76),
		Position = UDim2.fromOffset((order - 1) * 94, 0),
		Parent = UIController.bottomBar(),
	}, onClick)
	button:FindFirstChildOfClass("UICorner").CornerRadius = UDim.new(0.5, 0)
	create("ImageLabel", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.08),
		Size = UDim2.fromScale(0.56, 0.56),
		BackgroundTransparency = 1,
		Image = icon,
		ScaleType = Enum.ScaleType.Fit,
		Parent = button,
	})
	local word = label({
		Position = UDim2.fromScale(0, 0.64),
		Size = UDim2.fromScale(1, 0.3),
		Text = name,
		MaxTextSize = 18,
		Parent = button,
	})
	Components.textOutline(word, 2)
	return button, word
end

-- Builds AUTO and HIDE. `onHide(hidden)` runs each time HIDE is toggled.
function RollButtons.build(onHide: (boolean) -> ())
	UIController.bottomBar().ZIndex = 20 -- above the roll popup
	local auto, autoWord = roundButton("AUTO", Icons.autoSpin or "", 1, function()
		SettingsController.set("autoSpin", SettingsController.get("autoSpin") ~= true)
	end)
	local function paintAuto()
		local on = SettingsController.get("autoSpin") == true
		auto.BackgroundColor3 = if on then Components.Theme.Green else OFF_COLOR
		autoWord.Text = if on then "AUTO ON" else "AUTO"
	end
	SettingsController.changed:Connect(paintAuto)
	State.changed:Connect(paintAuto)
	paintAuto()

	local hidden = false
	local hide: TextButton, hideWord: TextLabel
	hide, hideWord = roundButton("HIDE", Icons.hide or "", 2, function()
		hidden = not hidden
		onHide(hidden)
		hide.BackgroundColor3 = if hidden then Components.Theme.Purple else OFF_COLOR
		hideWord.Text = if hidden then "SHOW" else "HIDE"
	end)
end

return RollButtons
