--!strict
-- The player's saved options (Config/PlayerSettings), a Settings menu for most of them, and
-- buttons that flip or cycle an option. Other controllers read options with SettingsController.get.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local PlayerSettings = require(ReplicatedStorage.Shared.Config.PlayerSettings)
local Icons = require(ReplicatedStorage.Shared.Config.Icons)
local Signal = require(ReplicatedStorage.Shared.Util.Signal)
local State = require(script.Parent.Parent.State)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme

local SettingsController = {}

-- Fires with (name, value) when an option changes, from a click or from the saved data.
SettingsController.changed = Signal.new() :: Signal.Signal<(string, boolean | string)>

local setSetting = Net.event("SetSetting")
-- This session's clicks win over the saved data, so a slow save never flips a button back.
local clicked: { [string]: boolean | string } = {}
local panel: ScrollingFrame? = nil
local panelOrder = 0

function SettingsController.get(name: string): boolean | string
	if clicked[name] ~= nil then
		return clicked[name]
	end
	local saved = State.data and State.data.settings and State.data.settings[name]
	if saved ~= nil then
		return saved
	end
	local option = PlayerSettings[name]
	return if option then option.default else false
end

function SettingsController.set(name: string, value: boolean | string)
	clicked[name] = value
	setSetting:FireServer(name, value)
	SettingsController.changed:Fire(name, value)
end

-- Repaints `paint` whenever the option changes, from a click here or the saved data.
local function watch(name: string, paint: () -> ())
	local last = SettingsController.get(name)
	State.changed:Connect(function()
		local now = SettingsController.get(name)
		if now ~= last then
			last = now
			paint()
			SettingsController.changed:Fire(name, now)
		end
	end)
	SettingsController.changed:Connect(function(changedName: string)
		if changedName == name then
			last = SettingsController.get(name)
			paint()
		end
	end)
	paint()
end

-- A button for an option: on/off options flip, choice options step to the next choice.
-- With no parent it goes in the side menu.
function SettingsController.addButton(
	name: string,
	labelText: string,
	color: Color3,
	parent: Instance?
): TextButton
	local option = PlayerSettings[name]
	local function onClick()
		local value = SettingsController.get(name)
		if option.choices then
			local index = table.find(option.choices, value :: string) or 0
			SettingsController.set(name, option.choices[index % #option.choices + 1])
		else
			SettingsController.set(name, not value)
		end
	end
	local button = if parent
		then Components.button({
			Text = labelText,
			Color = color,
			Size = UDim2.new(1, -8, 0, 44),
			Icon = Icons[name],
			IconSide = "left",
			Parent = parent,
		}, onClick)
		else UIController.addButton(labelText, color, onClick)

	watch(name, function()
		local value = SettingsController.get(name)
		local text = if type(value) == "boolean" then (if value then "On" else "Off") else value
		Components.setText(button, `{labelText}: {text}`)
		local off = value == false or value == "Off"
		button.BackgroundColor3 = if off then Theme.Disabled else color
	end)
	return button
end

-- The Settings menu's content, made on first use.
function SettingsController.panel(): ScrollingFrame
	if not panel then
		panel = UIController.addPanel("Settings", "Settings", Theme.Teal)
	end
	return panel :: ScrollingFrame
end

-- Adds an option button to the Settings menu, with a short explanation under it.
function SettingsController.addToPanel(
	name: string,
	labelText: string,
	color: Color3,
	hint: string
): TextButton
	local content = SettingsController.panel()
	panelOrder += 1
	local holder = Components.card(content, panelOrder, 76)
	holder.BackgroundTransparency = 1
	local button = SettingsController.addButton(name, labelText, color, holder)
	Components.label({
		Position = UDim2.fromOffset(0, 48),
		Size = UDim2.new(1, 0, 0, 20),
		Text = hint,
		TextColor3 = Theme.Muted,
		MaxTextSize = 15,
		Parent = holder,
	})
	return button
end

function SettingsController.start() end

return SettingsController
