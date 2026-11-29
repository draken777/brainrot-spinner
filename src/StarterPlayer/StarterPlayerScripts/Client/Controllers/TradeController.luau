--!strict
-- Trading: the "X wants to trade" popup and the trade window. The window shows both offers, the
-- Ready/Cancel buttons and this player's inventory (tap a brainrot to offer it, tap an offered
-- one to take it back). The server owns the trade; this only shows it and sends taps.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Economy = require(ReplicatedStorage.Shared.Economy)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local State = require(script.Parent.Parent.State)
local BrainrotCard = require(script.Parent.Parent.Ui.BrainrotCard)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local create, label = Components.create, Components.label

local TradeController = {}

local PANEL = "Trade"
local CELL = UDim2.fromOffset(70, 88)

local player = Players.LocalPlayer
local respond = Net.event("TradeRespond")
local act = Net.event("TradeAction")

type TradeState = {
	partner: string,
	mine: { string },
	theirs: { string },
	myReady: boolean,
	theirReady: boolean,
	balanced: boolean, -- the two offers are within 10% of each other in income
	myValue: number,
	theirValue: number,
}
local current: TradeState? = nil
local invitePopup: Frame? = nil

local content: ScrollingFrame
local myGrid: Frame
local theirGrid: Frame
local inventoryGrid: Frame
local theirTitle: TextLabel
local status: TextLabel
local readyButton: TextButton

local function grid(order: number, height: number?): Frame
	return create("Frame", {
		LayoutOrder = order,
		Size = UDim2.new(1, -8, 0, height or 110),
		AutomaticSize = if height then Enum.AutomaticSize.None else Enum.AutomaticSize.Y,
		BackgroundColor3 = Theme.Background,
		BackgroundTransparency = 0.3,
		Parent = content,
	}, {
		Components.corner(10),
		Components.padding(4),
		create("UIGridLayout", {
			CellSize = CELL,
			CellPadding = UDim2.fromOffset(6, 6),
			SortOrder = Enum.SortOrder.LayoutOrder,
		}),
	})
end

local function title(order: number, text: string): TextLabel
	local line = label({
		LayoutOrder = order,
		Size = UDim2.new(1, -8, 0, 26),
		Text = text,
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = 22,
		Parent = content,
	})
	Components.textOutline(line, 2)
	return line
end

local function clear(frame: Frame)
	for _, child in frame:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

-- Income per second with the player's multipliers, the same number the base shows.
local function boosted(perSecond: number): number
	return perSecond * (if State.data then Economy.incomeMultiplier(State.data) else 1)
end

-- One brainrot card with its $/s under it; onClick is optional.
local function card(parent: Frame, order: number, key: string, onClick: (() -> ())?)
	local def, variant = Economy.unit(key)
	if not def then
		return
	end
	local holder = create("TextButton", {
		LayoutOrder = order,
		Text = "",
		BackgroundTransparency = 1,
		AutoButtonColor = false,
		Parent = parent,
	})
	local frame = create(
		"Frame",
		{ Size = UDim2.new(1, 0, 1, -20), BackgroundTransparency = 1, Parent = holder }
	)
	BrainrotCard.create(def, frame, UDim2.fromScale(0, 0), UDim2.fromScale(1, 1), false, variant)
	local line = label({
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 18),
		Text = `{Format.money(boosted(Economy.unitIncome(key)))}/s`,
		TextColor3 = Theme.Cash,
		MaxTextSize = 16,
		Parent = holder,
	})
	Components.textOutline(line, 2)
	if onClick then
		holder.Activated:Connect(onClick)
	end
end

local function render()
	local trade = current
	if not trade then
		return
	end
	theirTitle.Text = `{trade.partner}'s offer`
	clear(myGrid)
	for i, key in trade.mine do
		card(myGrid, i, key, function()
			act:FireServer("remove", i)
		end)
	end
	clear(theirGrid)
	for i, key in trade.theirs do
		card(theirGrid, i, key)
	end
	-- What's left to offer: the inventory minus what's already in the offer.
	clear(inventoryGrid)
	local offered: { [string]: number } = {}
	for _, key in trade.mine do
		offered[key] = (offered[key] or 0) + 1
	end
	local inventory = if State.data then State.data.inventory else {}
	for _, key in inventory do
		if (offered[key] or 0) > 0 then
			offered[key] -= 1
		else
			card(inventoryGrid, -math.floor(Economy.unitIncome(key)), key, function()
				act:FireServer("add", key)
			end)
		end
	end
	if #inventory == 0 then
		label({
			Size = UDim2.fromOffset(300, 30),
			Text = "Your inventory is empty.",
			TextColor3 = Theme.Muted,
			MaxTextSize = 18,
			Parent = inventoryGrid,
		})
	end
	local you = if trade.myReady then "You: READY" else "You: not ready"
	local them = if trade.theirReady then `{trade.partner}: READY` else `{trade.partner}: not ready`
	local values =
		`{Format.money(boosted(trade.myValue))}/s vs {Format.money(boosted(trade.theirValue))}/s`
	status.Text = if trade.balanced
		then `{you}   |   {them}\n{values}`
		else `Must be within 10%: {values}`
	status.TextColor3 = if trade.balanced then Theme.Text else Theme.Red
	readyButton.BackgroundColor3 = if trade.myReady then Theme.Yellow else Theme.Green
	Components.setText(readyButton, if trade.myReady then "Unready" else "Ready")
end

local function showInvite(from: Player, seconds: number)
	if invitePopup then
		invitePopup:Destroy()
	end
	local popup = create("Frame", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.22),
		Size = UDim2.fromOffset(360, 110),
		BackgroundColor3 = Theme.Panel,
		ZIndex = 40,
		Parent = UIController.screen(),
	}, { Components.corner(14), Components.stroke(Theme.Purple, 4) })
	invitePopup = popup
	label({
		Position = UDim2.fromOffset(10, 8),
		Size = UDim2.new(1, -20, 0, 36),
		Text = `{from.DisplayName} wants to trade!`,
		MaxTextSize = 24,
		ZIndex = 41,
		Parent = popup,
	})
	local function answer(yes: boolean)
		if popup.Parent then
			popup:Destroy()
			respond:FireServer(yes)
		end
	end
	Components.button({
		Text = "Accept",
		Color = Theme.Green,
		Size = UDim2.fromOffset(150, 46),
		Position = UDim2.fromOffset(16, 54),
		Parent = popup,
	}, function()
		answer(true)
	end)
	Components.button({
		Text = "Decline",
		Color = Theme.Red,
		Size = UDim2.fromOffset(150, 46),
		Position = UDim2.new(1, -166, 0, 54),
		Parent = popup,
	}, function()
		answer(false)
	end)
	task.delay(seconds, function()
		if popup.Parent then
			popup:Destroy()
		end
	end)
end

-- The player's own Trade prompt stays hidden (others see it on their character).
local function hideOwnPrompt(character: Model)
	local function check(instance: Instance)
		if instance:IsA("ProximityPrompt") and instance:GetAttribute("TradePrompt") then
			instance.Enabled = false
		end
	end
	for _, descendant in character:GetDescendants() do
		check(descendant)
	end
	character.DescendantAdded:Connect(check)
end

function TradeController.start()
	content = UIController.addPanel(PANEL, "Trade", Theme.Purple, nil, false)
	title(1, "Your offer (tap to take back)")
	myGrid = grid(2, 98)
	theirTitle = title(3, "Their offer")
	theirGrid = grid(4, 98)
	local bar = create("Frame", {
		LayoutOrder = 5,
		Size = UDim2.new(1, -8, 0, 50),
		BackgroundTransparency = 1,
		Parent = content,
	})
	status = label({
		Size = UDim2.new(1, -260, 1, 0),
		Text = "",
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = 20,
		Parent = bar,
	})
	Components.textOutline(status, 2)
	readyButton = Components.button({
		Text = "Ready",
		Color = Theme.Green,
		Size = UDim2.fromOffset(120, 46),
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -130, 0, 2),
		Parent = bar,
	}, function()
		act:FireServer("ready")
	end)
	Components.button({
		Text = "Cancel",
		Color = Theme.Red,
		Size = UDim2.fromOffset(120, 46),
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, 0, 0, 2),
		Parent = bar,
	}, function()
		act:FireServer("cancel")
	end)
	title(6, "Your inventory (tap to offer)")
	inventoryGrid = grid(7)

	-- Closing the window with X cancels the trade.
	local frame = content.Parent :: Frame
	frame:GetPropertyChangedSignal("Visible"):Connect(function()
		if not frame.Visible and current then
			act:FireServer("cancel")
		end
	end)

	Net.event("TradeInvite").OnClientEvent:Connect(showInvite)
	Net.event("TradeUpdate").OnClientEvent:Connect(function(trade: TradeState?)
		current = trade
		if trade then
			if invitePopup then
				invitePopup:Destroy()
			end
			UIController.open(PANEL)
			render()
		elseif UIController.isOpen(PANEL) then
			UIController.toggle(PANEL)
		end
	end)
	State.changed:Connect(render)

	if player.Character then
		hideOwnPrompt(player.Character)
	end
	player.CharacterAdded:Connect(hideOwnPrompt)
end

return TradeController
