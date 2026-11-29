--!strict
-- Collection index: a card for every brainrot. Ones the player has rolled show their picture and
-- worth; the rest stay hidden as "???" cards with only their rarity. Selling starts from here too.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Brainrots = require(ReplicatedStorage.Shared.Config.Brainrots)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Rarities = require(ReplicatedStorage.Shared.Config.Rarities)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)
local State = require(script.Parent.Parent.State)
local BrainrotCard = require(script.Parent.Parent.Ui.BrainrotCard)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local create, label = Components.create, Components.label

local IndexController = {}

local CARD_WIDTH, CARD_HEIGHT = 120, 160

-- How many of a brainrot's colors (Normal included) the player has owned.
local function variantsFound(id: string): number
	local data = State.data
	if not data then
		return 0
	end
	local count = 0
	for _, variant in Variants.list do
		if data.ownedEver[Variants.key(id, variant.id)] then
			count += 1
		end
	end
	return count
end

local function isFound(id: string): boolean
	local data = State.data
	return data ~= nil and (data.ownedEver[id] == true or data.seen[id] == true)
end

function IndexController.start()
	local content = UIController.addPanel("Index", "Brainrot Index", Theme.Yellow)
	Components.button({
		Text = "Open Inventory",
		Color = Theme.Green,
		Size = UDim2.new(1, -8, 0, 44),
		LayoutOrder = 0,
		Parent = content,
	}, function()
		UIController.open("Inventory")
	end)
	local summary = label({
		LayoutOrder = 1,
		Size = UDim2.new(1, -8, 0, 28),
		Text = "",
		TextColor3 = Theme.Muted,
		MaxTextSize = 20,
		Parent = content,
	})

	local grid = create("Frame", {
		LayoutOrder = 2,
		Size = UDim2.new(1, -8, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		BackgroundTransparency = 1,
		Parent = content,
	}, {
		create("UIGridLayout", {
			CellSize = UDim2.fromOffset(CARD_WIDTH, CARD_HEIGHT + 22),
			CellPadding = UDim2.fromOffset(8, 8),
			SortOrder = Enum.SortOrder.LayoutOrder,
		}),
	})

	-- Cards are rebuilt only when the set of found brainrots changes, not on every data update.
	local lastFoundKey = ""
	local function refresh()
		local found, key = 0, {}
		for _, def in Brainrots.list do
			if isFound(def.id) then
				found += 1
				table.insert(key, `{def.id}{variantsFound(def.id)}`)
			end
		end
		summary.Text =
			`Collected {found}/{#Brainrots.list}   ·   Every new brainrot and color gives gems once`
		local foundKey = table.concat(key, ",")
		if foundKey == lastFoundKey and #grid:GetChildren() > 1 then
			return
		end
		lastFoundKey = foundKey

		for _, child in grid:GetChildren() do
			if child:IsA("Frame") then
				child:Destroy()
			end
		end
		for i, def in Brainrots.list do
			local unlocked = isFound(def.id)
			local cell =
				create("Frame", { LayoutOrder = i, BackgroundTransparency = 1, Parent = grid })
			BrainrotCard.create(
				def,
				cell,
				UDim2.fromOffset(0, 0),
				UDim2.fromOffset(CARD_WIDTH, CARD_HEIGHT),
				not unlocked
			)
			label({
				Position = UDim2.fromOffset(0, CARD_HEIGHT + 2),
				Size = UDim2.new(1, 0, 0, 20),
				Text = if unlocked
					then `{Format.money(def.price)}  ·  {variantsFound(def.id)}/{#Variants.list} mutations`
					else def.rarity,
				TextColor3 = if unlocked then Theme.Green else Rarities[def.rarity].color,
				MaxTextSize = 15,
				Parent = cell,
			})
		end
	end

	State.changed:Connect(refresh)
	refresh()
end

return IndexController
