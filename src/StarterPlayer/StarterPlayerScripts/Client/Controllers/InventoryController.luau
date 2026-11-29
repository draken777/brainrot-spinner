--!strict
-- Inventory menu: a wide window with a blue header, tabs on the left (Brainrots, Dice, Potions)
-- and a grid of picture cards with each brainrot's $/s. Tap a card to pick it, then Hold or Sell it
-- from the bar at the bottom, which also has Place Best, Sell All, Auto Sell and how full the
-- inventory is. On the Potions tab the Hold button becomes Use.
-- Holding one gives a Tool; while the player carries it, their empty pedestals show a "Place here"
-- prompt (made by the server).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Dice = require(ReplicatedStorage.Shared.Config.Dice)
local Economy = require(ReplicatedStorage.Shared.Economy)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Icons = require(ReplicatedStorage.Shared.Config.Icons)
local Net = require(ReplicatedStorage.Shared.Net)
local Rarities = require(ReplicatedStorage.Shared.Config.Rarities)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local UiStyle = require(ReplicatedStorage.Shared.Config.UiStyle)
local State = require(script.Parent.Parent.State)
local BrainrotCard = require(script.Parent.Parent.Ui.BrainrotCard)
local Components = require(script.Parent.Parent.Ui.Components)
local InventoryPotions = require(script.Parent.Parent.Ui.InventoryPotions)
local SettingsController = require(script.Parent.SettingsController)
local RollRevealController = require(script.Parent.RollRevealController)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local create, label = Components.create, Components.label

local InventoryController = {}

local STYLE = UiStyle.Inventory
local CELL_HEIGHT = 122 -- card plus its $/s line (fits one row even on small phones)
local CONFIRM_SECONDS = 3

local player = Players.LocalPlayer
local holdUnit = Net.event("HoldUnit")
local sellUnit = Net.event("SellUnit")
local sellAll = Net.event("SellAll")
local placeBest = Net.event("PlaceBest")
local usePotion = Net.event("UsePotion")

local tab = "Brainrots"
local selected: number? = nil -- inventory index of the picked card
local selectedPotion: string? = nil -- potion id picked on the Potions tab
local grid: Frame
local capacity: TextLabel
local holdButton: TextButton
local sellButton: TextButton
local tabButtons: { [string]: TextButton } = {}
local lastKey = ""

local function inventory(): { string }
	return if State.data then State.data.inventory else {}
end

local function clearGrid()
	for _, child in grid:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

-- One picture card in the grid, with a line of text under it. Returns the card's outline.
local function cell(
	order: number,
	build: (Frame) -> (),
	text: string,
	textColor: Color3,
	onClick: () -> ()
): UIStroke
	local holder = create(
		"TextButton",
		{ LayoutOrder = order, Text = "", BackgroundTransparency = 1, Parent = grid }
	)
	local frame = create(
		"Frame",
		{ Size = UDim2.new(1, 0, 1, -22), BackgroundTransparency = 1, Parent = holder }
	)
	build(frame)
	local outline = create("UIStroke", {
		Color = Theme.Yellow,
		Thickness = 0,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		Parent = frame,
	})
	local line = label({
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 20),
		Text = text,
		TextColor3 = textColor,
		MaxTextSize = 18,
		Parent = holder,
	})
	Components.textOutline(line, 2)
	holder.Activated:Connect(onClick)
	return outline
end

local function paintActions()
	if tab == "Potions" then
		local usable = InventoryPotions.canUse(State.data, selectedPotion)
		holdButton.BackgroundColor3 = if usable then Theme.Green else Theme.Disabled
		Components.setText(holdButton, "Use")
		sellButton.BackgroundColor3 = Theme.Disabled
		Components.setText(sellButton, "Sell")
		return
	end
	Components.setText(holdButton, "Hold")
	local key = selected and inventory()[selected]
	holdButton.BackgroundColor3 = if key then Theme.Blue else Theme.Disabled
	sellButton.BackgroundColor3 = if key then Theme.Red else Theme.Disabled
	Components.setText(
		sellButton,
		if key then `Sell {Format.money(Economy.sellPrice(key))}` else "Sell"
	)
end

local function rebuildBrainrots()
	local list = inventory()
	-- Brainrots still spinning in the roll animation stay hidden until they land.
	local hide = table.clone(RollRevealController.pending)
	local key = "units:"
		.. table.concat(list, ",")
		.. ":"
		.. tostring(selected)
		.. ":"
		.. tostring(next(hide))
	if key == lastKey then
		return
	end
	lastKey = key
	clearGrid()
	local multiplier = if State.data then Economy.incomeMultiplier(State.data) else 1
	for index = #list, 1, -1 do -- newest first, so the hidden copy is the new one
		local unit = list[index]
		local def, variant = Economy.unit(unit)
		if (hide[unit] or 0) > 0 then
			hide[unit] -= 1
			def = nil
		end
		if def then
			local outline = cell(
				-math.floor(Economy.unitIncome(unit)),
				function(frame)
					BrainrotCard.create(
						def,
						frame,
						UDim2.fromScale(0, 0),
						UDim2.fromScale(1, 1),
						false,
						variant
					)
				end,
				`{Format.money(Economy.unitIncome(unit) * multiplier)}/s`,
				Theme.Cash,
				function()
					selected = if selected == index then nil else index
					lastKey = ""
					rebuildBrainrots()
					paintActions()
				end
			)
			if selected == index then
				outline.Thickness = 4
			end
		end
	end
	if #list == 0 then
		label({
			Size = UDim2.new(1, 0, 0, 40),
			Text = "No brainrots here. Roll some dice!",
			TextColor3 = Theme.Muted,
			MaxTextSize = 20,
			Parent = grid,
		})
	end
end

local function rebuildDice()
	local data = State.data
	local parts = {}
	for id, count in if data then data.dice else {} do
		table.insert(parts, `{id}={count}`)
	end
	table.sort(parts)
	local key = "dice:" .. table.concat(parts, ",")
	if key == lastKey then
		return
	end
	lastKey = key
	clearGrid()
	local any = false
	for i, def in Dice.list do
		local count = if data then data.dice[def.id] or 0 else 0
		if count > 0 then
			any = true
			cell(
				i,
				function(frame)
					create("Frame", {
						Size = UDim2.fromScale(1, 1),
						BackgroundColor3 = Theme.Card,
						Parent = frame,
					}, {
						Components.corner(12),
						Components.stroke(Rarities[def.rarity].color, 3),
						create("ImageLabel", {
							AnchorPoint = Vector2.new(0.5, 0.5),
							Position = UDim2.fromScale(0.5, 0.5),
							Size = UDim2.fromScale(0.8, 0.8),
							BackgroundTransparency = 1,
							Image = def.image,
							ScaleType = Enum.ScaleType.Fit,
						}),
					})
				end,
				`{def.displayName} x{count}`,
				Theme.Text,
				function()
					-- Put that dice in the player's hand.
					local backpack = player:FindFirstChildOfClass("Backpack")
					local humanoid = player.Character
						and player.Character:FindFirstChildOfClass("Humanoid")
					for _, tool in if backpack then backpack:GetChildren() else {} do
						if
							tool:IsA("Tool")
							and tool:GetAttribute("DiceId") == def.id
							and humanoid
						then
							humanoid:EquipTool(tool)
							UIController.toggle("Inventory")
						end
					end
				end
			)
		end
	end
	if not any then
		label({
			Size = UDim2.new(1, 0, 0, 40),
			Text = "No dice. Buy some at the Dice Shop!",
			TextColor3 = Theme.Muted,
			MaxTextSize = 20,
			Parent = grid,
		})
	end
end

local function rebuildPotions()
	local key = InventoryPotions.key(State.data, selectedPotion)
	if key == lastKey then
		return
	end
	lastKey = key
	clearGrid()
	InventoryPotions.draw(grid, cell, State.data, selectedPotion, function(id)
		selectedPotion = if selectedPotion == id then nil else id
		rebuildPotions()
		paintActions()
	end)
end

local function rebuild()
	local list = inventory()
	if selected and not list[selected] then
		selected = nil
	end
	capacity.Text = `{#list}/{Settings.InventoryLimit}`
	capacity.TextColor3 = if #list >= Settings.InventoryLimit then Theme.Red else Theme.Text
	for name, button in tabButtons do
		button.BackgroundColor3 = if name == tab then Theme.Blue else Theme.Card
	end
	if tab == "Dice" then
		rebuildDice()
	elseif tab == "Potions" then
		rebuildPotions()
	else
		rebuildBrainrots()
	end
	paintActions()
end

-- The window: wider than other menus, with a blue header, tabs and a bottom bar.
local function dress(content: ScrollingFrame)
	local frame = content.Parent :: Frame
	frame.Size = STYLE.Size
	frame.Position = STYLE.Position
	local constraint = frame:FindFirstChildOfClass("UISizeConstraint")
	if constraint then
		constraint.MaxSize = STYLE.MaxSize
	end
	-- Blue header behind the title, with a light check pattern.
	local header = create("Frame", {
		Name = "Header",
		Size = UDim2.new(1, 0, 0, 54),
		BackgroundColor3 = STYLE.HeaderColor,
		ZIndex = 0,
		Parent = frame,
	}, {
		Components.corner(16),
		create("UIGradient", {
			Rotation = 0,
			Color = ColorSequence.new({
				ColorSequenceKeypoint.new(0, Color3.new(1, 1, 1)),
				ColorSequenceKeypoint.new(0.25, Color3.fromRGB(210, 220, 255)),
				ColorSequenceKeypoint.new(0.5, Color3.new(1, 1, 1)),
				ColorSequenceKeypoint.new(0.75, Color3.fromRGB(210, 220, 255)),
				ColorSequenceKeypoint.new(1, Color3.new(1, 1, 1)),
			}),
		}),
	})
	create("ImageLabel", {
		Position = UDim2.fromOffset(10, 6),
		Size = UDim2.fromOffset(42, 42),
		BackgroundTransparency = 1,
		Image = Icons.Inventory or "",
		ScaleType = Enum.ScaleType.Fit,
		ZIndex = 2,
		Parent = header,
	})
	for _, child in frame:GetChildren() do
		if child:IsA("TextLabel") then
			child.Position = UDim2.fromOffset(60, 8) -- the title, moved right of the icon
			Components.textOutline(child, 3)
		end
	end

	-- Tabs down the left side.
	local tabs = create("Frame", {
		Position = UDim2.fromOffset(8, 62),
		Size = UDim2.new(0, 92, 1, -122),
		BackgroundTransparency = 1,
		Parent = frame,
	}, {
		create("UIListLayout", { Padding = UDim.new(0, 8) }),
	})
	for _, name in { "Brainrots", "Dice", "Potions" } do
		tabButtons[name] = Components.button({
			Text = name,
			Color = Theme.Card,
			Size = UDim2.new(1, 0, 0, 48),
			MaxTextSize = 18,
			Parent = tabs,
		}, function()
			tab = name
			selected = nil
			selectedPotion = nil
			lastKey = ""
			rebuild()
		end)
	end
	content.Position = UDim2.fromOffset(108, 62)
	content.Size = UDim2.new(1, -116, 1, -122)

	-- The bar along the bottom.
	local bar = create("Frame", {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 8, 1, -8),
		Size = UDim2.new(1, -16, 0, 44),
		BackgroundTransparency = 1,
		Parent = frame,
	}, {
		create("UIListLayout", {
			FillDirection = Enum.FillDirection.Horizontal,
			Padding = UDim.new(0, 6),
			VerticalAlignment = Enum.VerticalAlignment.Center,
		}),
	})
	local function barButton(text: string, color: Color3, onClick: () -> ()): TextButton
		return Components.button({
			Text = text,
			Color = color,
			Size = UDim2.new(0.17, -6, 1, 0),
			MaxTextSize = 18,
			Parent = bar,
		}, onClick)
	end
	holdButton = barButton("Hold", Theme.Disabled, function()
		if tab == "Potions" then
			if selectedPotion and InventoryPotions.canUse(State.data, selectedPotion) then
				usePotion:FireServer(selectedPotion)
			end
			return
		end
		local key = selected and inventory()[selected]
		if selected and key then
			holdUnit:FireServer(selected, key)
			UIController.toggle("Inventory")
		end
	end)
	sellButton = barButton("Sell", Theme.Disabled, function()
		local key = selected and inventory()[selected]
		if selected and key then
			sellUnit:FireServer("inventory", selected, key)
			selected = nil
		end
	end)
	barButton("Place Best", Theme.Green, function()
		placeBest:FireServer()
	end)
	-- Sell All needs a second tap within a few seconds, so nobody sells everything by accident.
	local confirmUntil = 0
	local sellAllButton: TextButton
	sellAllButton = barButton("Sell All", Theme.Red, function()
		if os.clock() < confirmUntil then
			confirmUntil = 0
			sellAllButton.Text = "Sell All"
			sellAll:FireServer()
			return
		end
		confirmUntil = os.clock() + CONFIRM_SECONDS
		sellAllButton.Text = "Tap again!"
		task.delay(CONFIRM_SECONDS, function()
			if os.clock() >= confirmUntil then
				sellAllButton.Text = "Sell All"
			end
		end)
	end)
	local autoSell = SettingsController.addButton("autoSell", "Auto Sell", Theme.Yellow, bar)
	autoSell.Size = UDim2.new(0.2, -6, 1, 0)
	capacity = label({ Size = UDim2.new(0.12, 0, 1, 0), Text = "", MaxTextSize = 26, Parent = bar })
	Components.textOutline(capacity, 3)

	grid = create("Frame", {
		Size = UDim2.new(1, -8, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		BackgroundTransparency = 1,
		Parent = content,
	}, {
		create("UIGridLayout", {
			CellSize = UDim2.new(1 / STYLE.Columns, -8, 0, CELL_HEIGHT),
			CellPadding = UDim2.fromOffset(8, 8),
			SortOrder = Enum.SortOrder.LayoutOrder,
		}),
	})
end

-- This player's pedestal "Place here" prompts, shown only while they carry a brainrot.
local placePrompts: { [ProximityPrompt]: boolean } = {}

local function trackPrompt(instance: Instance)
	if instance:IsA("ProximityPrompt") and instance:GetAttribute("PlacePrompt") then
		if instance:GetAttribute("OwnerUserId") == player.UserId then
			placePrompts[instance] = true
		else
			instance.Enabled = false
		end
	end
end

local function updatePlacePrompts()
	local character = player.Character
	local tool = character and character:FindFirstChildOfClass("Tool")
	local holding = tool ~= nil and tool:GetAttribute("UnitKey") ~= nil
	for placePrompt in placePrompts do
		if placePrompt.Parent then
			placePrompt.Enabled = holding
		else
			placePrompts[placePrompt] = nil
		end
	end
end

function InventoryController.start()
	local content = UIController.addPanel("Inventory", "Inventory", STYLE.HeaderColor, function()
		lastKey = ""
		rebuild()
	end)
	dress(content)

	local function refresh()
		if UIController.isOpen("Inventory") then
			rebuild()
		end
	end
	State.changed:Connect(refresh)
	RollRevealController.revealed:Connect(refresh)
	task.spawn(function()
		local plots = workspace:WaitForChild("Plots")
		plots.DescendantAdded:Connect(trackPrompt)
		for _, descendant in plots:GetDescendants() do
			trackPrompt(descendant)
		end
	end)
	local elapsed = 0
	RunService.Heartbeat:Connect(function(dt: number)
		elapsed += dt
		if elapsed >= 0.25 then
			elapsed = 0
			updatePlacePrompts()
			if tab == "Potions" then
				refresh() -- active potions count down
			end
		end
	end)
end

return InventoryController
