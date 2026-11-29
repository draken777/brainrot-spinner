--!strict
-- Rebirth menu with a confirmation step, so nobody resets by accident.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Economy = require(ReplicatedStorage.Shared.Economy)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Rebirth = require(ReplicatedStorage.Shared.Config.Rebirth)
local State = require(script.Parent.Parent.State)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local label = Components.label

local RebirthController = {}

local rebirthRemote = Net.event("Rebirth")

function RebirthController.start()
	local content = UIController.addPanel("Rebirth", "Rebirth", Theme.Accent)

	local info = Components.card(content, 1, 110)
	local summary = label({ Size = UDim2.new(1, 0, 0, 34), Text = "", Parent = info })
	local costLabel = label({
		Position = UDim2.fromOffset(0, 38),
		Size = UDim2.new(1, 0, 0, 28),
		Text = "",
		TextColor3 = Theme.Yellow,
		MaxTextSize = 22,
		Parent = info,
	})
	local _, setProgress = Components.progressBar(
		info,
		{ Position = UDim2.fromOffset(0, 74), Size = UDim2.new(1, 0, 0, 18), Color = Theme.Accent }
	)

	local explain = Components.card(content, 2, 70)
	label({
		Size = UDim2.fromScale(1, 1),
		Text = "Rebirthing resets your cash, brainrots and dice. You keep your upgrades, gems, index and rewards, and earn more money forever.",
		TextColor3 = Theme.Muted,
		TextWrapped = true,
		MaxTextSize = 18,
		Parent = explain,
	})

	local actions = Components.card(content, 3, 56)
	actions.BackgroundTransparency = 1
	local confirmButton: TextButton
	local cancelButton: TextButton
	local rebirthButton = Components.button(
		{ Text = "Rebirth", Color = Theme.Accent, Size = UDim2.fromScale(1, 1), Parent = actions },
		function()
			confirmButton.Visible = true
			cancelButton.Visible = true
		end
	)
	confirmButton = Components.button({
		Text = "Yes, rebirth!",
		Color = Theme.Red,
		Size = UDim2.fromScale(0.49, 1),
		Parent = actions,
	}, function()
		rebirthRemote:FireServer()
		confirmButton.Visible = false
		cancelButton.Visible = false
	end)
	cancelButton = Components.button({
		Text = "Cancel",
		Color = Theme.Disabled,
		Size = UDim2.fromScale(0.49, 1),
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.fromScale(1, 0),
		Parent = actions,
	}, function()
		confirmButton.Visible = false
		cancelButton.Visible = false
	end)
	confirmButton.Visible = false
	cancelButton.Visible = false

	local function refresh()
		local rebirths = if State.data then State.data.rebirths else 0
		local cost = Rebirth.costFor(rebirths)
		local cash = State.cash()
		local slotsNow = Economy.slotCount({ placed = {}, upgrades = {}, rebirths = rebirths })
		local slotsNext = Economy.slotCount({ placed = {}, upgrades = {}, rebirths = rebirths + 1 })
		local slotText = if slotsNext > slotsNow
			then `   ·   Pedestals {slotsNow} → {slotsNext}`
			else ""
		local income =
			`Income x{Rebirth.multiplierFor(rebirths)} → x{Rebirth.multiplierFor(rebirths + 1)}`
		local luck = `Luck x{Rebirth.luckFor(rebirths)} → x{Rebirth.luckFor(rebirths + 1)}`
		summary.Text = `Rebirths: {rebirths}   ·   {income}   ·   {luck}{slotText}`
		costLabel.Text = `Cost: {Format.money(cost)}  (you have {Format.money(cash)})`
		setProgress(cash / cost)
		local canAfford = cash >= cost
		rebirthButton.BackgroundColor3 = if canAfford then Theme.Accent else Theme.Disabled
		rebirthButton.Text = if canAfford
			then "Rebirth"
			else `Need {Format.money(cost - cash)} more`
		-- Keep the confirm step hidden while the confirm buttons cover the main one.
		rebirthButton.Visible = not confirmButton.Visible
		if not canAfford then
			confirmButton.Visible = false
			cancelButton.Visible = false
			rebirthButton.Visible = true
		end
	end

	confirmButton:GetPropertyChangedSignal("Visible"):Connect(refresh)
	State.changed:Connect(refresh)
	State.cashChanged:Connect(refresh)
	refresh()
end

return RebirthController
