--!strict
-- Dice Shop menu (opened at the Dice Shop stall): an amount picker (x1, x10, x100) and one row per
-- dice with the price for that amount and how many the player holds. The "i" button lists the brainrots inside with their odds, and the mutation
-- odds with the player's luck.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Brainrots = require(ReplicatedStorage.Shared.Config.Brainrots)
local Dice = require(ReplicatedStorage.Shared.Config.Dice)
local Economy = require(ReplicatedStorage.Shared.Economy)
local GamePasses = require(ReplicatedStorage.Shared.Config.GamePasses)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Rarities = require(ReplicatedStorage.Shared.Config.Rarities)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)
local State = require(script.Parent.Parent.State)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local create, label = Components.create, Components.label

local DiceShopController = {}

local COLLECTED_COLOR = "#78FF8C"

type Row = { def: Dice.DiceDef, info: TextLabel, button: TextButton, details: TextLabel }

local buyDice = Net.event("BuyDice")
local rows: { Row } = {}
local amount = 1 -- how many one click buys (one of Settings.DiceBuyAmounts)
local amountButtons: { [number]: TextButton } = {}

-- "Mutations: Gold 8% (x1.5 cash), ..." using the player's luck, the same way the server rolls.
local function mutationsText(): string
	local data = State.data
	local luck = if data then Economy.luckMultiplier(data) else 1
	if GamePasses.owns(Players.LocalPlayer, "luck") then
		luck *= GamePasses.LuckMultiplier
	end
	local chances = Variants.chances(luck)
	local parts = {}
	for i = 2, #Variants.list do
		local def = Variants.list[i]
		local chance = chances[def.id]
		local shown = if chance >= 1
			then string.format("%.1f", chance)
			else string.format("%.2f", chance)
		table.insert(
			parts,
			`<font color="#{def.color:ToHex()}"><b>{def.displayName}</b></font> {shown}% (x{def.multiplier} cash)`
		)
	end
	return "<b>Mutations</b> on every roll: " .. table.concat(parts, ",  ")
end

-- "Common 85% (10.6% each): Name, Name..." per rarity, collected names in green.
local function detailsText(def: Dice.DiceDef): string
	local data = State.data
	local lines = {}
	for _, rarity in Dice.raritiesOf(def) do
		local names = {}
		for _, id in def.pool do
			local brainrot = Brainrots.byId[id]
			if brainrot and brainrot.rarity == rarity then
				local collected = data and (data.ownedEver[id] or data.seen[id])
				table.insert(
					names,
					if collected
						then `<font color="{COLLECTED_COLOR}">{brainrot.displayName}</font>`
						else brainrot.displayName
				)
			end
		end
		local chance = def.weights[rarity]
		local hex = Rarities[rarity].color:ToHex()
		table.insert(
			lines,
			`<font color="#{hex}"><b>{rarity} {chance}%</b> ({string.format("%.1f", chance / #names)}% each)</font>: {table.concat(
				names,
				", "
			)}`
		)
	end
	table.insert(lines, mutationsText())
	return table.concat(lines, "\n")
		.. '\n<font color="#BEB4DC">Green = already collected. Luck raises the rarer odds and the mutation odds. Fuse 2 of the same at the Fusion Machine for the next mutation.</font>'
end

local function refresh()
	local cash = State.cash()
	for _, row in rows do
		local held = if State.data then State.data.dice[row.def.id] or 0 else 0
		local rebirths = if State.data then State.data.rebirths else 0
		local locked = row.def.rebirth ~= nil and rebirths < row.def.rebirth
		row.info.Text = if locked
			then `Opens at Rebirth {row.def.rebirth}`
			else `{#row.def.pool} brainrots inside  ·  You have {held}`
		row.info.TextColor3 = if locked then Theme.Red else Theme.Muted
		local price = row.def.price * amount
		Components.setText(
			row.button,
			if locked then `Rebirth {row.def.rebirth}` else Format.money(price)
		)
		row.button.BackgroundColor3 = if not locked and cash >= price
			then Theme.Green
			else Theme.Disabled
		if row.details.Visible then
			row.details.Text = detailsText(row.def)
		end
	end
end

local function addRow(content: ScrollingFrame, order: number, def: Dice.DiceDef)
	local rarityColor = Rarities[def.rarity].color
	local card = Components.card(content, order, 84)
	card.AutomaticSize = Enum.AutomaticSize.Y

	create("ImageLabel", {
		Size = UDim2.fromOffset(64, 64),
		Position = UDim2.fromOffset(-2, -2),
		BackgroundTransparency = 1,
		Image = def.image,
		Parent = card,
	})

	local title = label({
		Position = UDim2.fromOffset(70, 0),
		Size = UDim2.new(1, -210, 0, 30),
		RichText = true,
		Text = "",
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = 24,
		Parent = card,
	})
	title.Text = `{def.displayName} | <font color="#{rarityColor:ToHex()}">{def.rarity}</font>`
	local info = label({
		Position = UDim2.fromOffset(70, 32),
		Size = UDim2.new(1, -210, 0, 22),
		Text = "",
		TextColor3 = Theme.Muted,
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = 17,
		Parent = card,
	})

	local details = create("TextLabel", {
		Position = UDim2.fromOffset(0, 70),
		Size = UDim2.new(1, 0, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		BackgroundTransparency = 1,
		Font = Theme.Font,
		RichText = true,
		TextWrapped = true,
		TextSize = 15,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = Theme.Text,
		Text = "",
		Visible = false,
		Parent = card,
	})

	local button = Components.button({
		Text = Format.money(def.price),
		Size = UDim2.fromOffset(120, 44),
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -46, 0, 8),
		Parent = card,
	}, function()
		buyDice:FireServer(def.id, amount)
	end)
	Components.button({
		Text = "i",
		Color = Theme.Blue,
		Size = UDim2.fromOffset(38, 38),
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, 0, 0, 11),
		Parent = card,
	}, function()
		details.Visible = not details.Visible
		details.Text = detailsText(def)
	end)

	table.insert(rows, { def = def, info = info, button = button, details = details })
end

-- "Buy: x1 x10 x100" buttons; the picked one is blue.
local function addAmountPicker(content: ScrollingFrame)
	local picker = create("Frame", {
		LayoutOrder = 0,
		Size = UDim2.new(1, -8, 0, 42),
		BackgroundTransparency = 1,
		Parent = content,
	}, {
		create("UIListLayout", {
			FillDirection = Enum.FillDirection.Horizontal,
			VerticalAlignment = Enum.VerticalAlignment.Center,
			Padding = UDim.new(0, 8),
			SortOrder = Enum.SortOrder.LayoutOrder,
		}),
	})
	label({
		LayoutOrder = 0,
		Size = UDim2.fromOffset(50, 36),
		Text = "Buy:",
		MaxTextSize = 20,
		Parent = picker,
	})
	local function paint()
		for value, button in amountButtons do
			button.BackgroundColor3 = if value == amount then Theme.Blue else Theme.Disabled
		end
	end
	for i, value in Settings.DiceBuyAmounts do
		amountButtons[value] = Components.button(
			{ Text = `x{value}`, LayoutOrder = i, Size = UDim2.fromOffset(76, 36), Parent = picker },
			function()
				amount = value
				paint()
				refresh()
			end
		)
	end
	paint()
end

function DiceShopController.start()
	local content = UIController.addPanel("DiceShop", "Dice Shop", Theme.Blue, refresh, false)
	label({
		LayoutOrder = -1,
		Size = UDim2.new(1, -8, 0, 24),
		Text = "Buy a dice, hold it from your hotbar and click to roll!",
		TextColor3 = Theme.Muted,
		MaxTextSize = 18,
		Parent = content,
	})
	addAmountPicker(content)
	for i, def in Dice.list do
		addRow(content, i, def)
	end
	State.changed:Connect(refresh)
	State.cashChanged:Connect(refresh)
	refresh()
end

return DiceShopController
