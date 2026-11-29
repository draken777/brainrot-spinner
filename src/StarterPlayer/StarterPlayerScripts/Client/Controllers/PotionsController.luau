--!strict
-- Potions menu (opened at the Potions stall): each potion with its effect, price, how many the
-- player has and how many are left in this hour's stock. Bought potions go to the Inventory's
-- Potions tab, where they are used.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Potions = require(ReplicatedStorage.Shared.Config.Potions)
local State = require(script.Parent.Parent.State)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local create, label = Components.create, Components.label

local PotionsController = {}

type Row = { def: Potions.PotionDef, status: TextLabel, button: TextButton }

local buyPotion = Net.event("BuyPotion")
local rows: { Row } = {}

-- How many of a potion the player can still buy this hour.
local function inStock(def: Potions.PotionDef, window: number): number
	local stock = State.data and State.data.potionStock
	local bought = if stock and stock.window == window then stock.bought[def.id] or 0 else 0
	return math.max(0, Potions.stockFor(def, window) - bought)
end

local function refresh()
	local cash = State.cash()
	local now = os.time()
	local window, restockAt = Potions.stockWindow(now)
	for _, row in rows do
		local owned = if State.data and State.data.potions
			then State.data.potions[row.def.id] or 0
			else 0
		local stock = inStock(row.def, window)
		local stockText = if stock > 0
			then `Stock {stock}/{Potions.stockFor(row.def, window)} · restock in {Format.duration(
				restockAt - now
			)}`
			else `Sold out · restock in {Format.duration(restockAt - now)}`
		row.status.Text = if owned > 0 then `You have {owned} · {stockText}` else stockText
		row.status.TextColor3 = if stock == 0
			then Theme.Red
			elseif owned > 0 then Theme.Green
			else Theme.Muted
		row.button.BackgroundColor3 = if stock > 0 and cash >= row.def.price
			then Theme.Green
			else Theme.Disabled
	end
end

function PotionsController.start()
	local content = UIController.addPanel("Potions", "Potions", Theme.Green, refresh, false)
	for i, def in Potions.list do
		local card = Components.card(content, i, 76)
		create("ImageLabel", {
			Position = UDim2.fromOffset(-4, -4),
			Size = UDim2.fromOffset(64, 64),
			BackgroundTransparency = 1,
			Image = def.image,
			ScaleType = Enum.ScaleType.Fit,
			Parent = card,
		})
		label({
			Position = UDim2.fromOffset(56, 0),
			Size = UDim2.new(1, -200, 0, 28),
			Text = `{def.displayName}  ·  {def.description}`,
			TextXAlignment = Enum.TextXAlignment.Left,
			MaxTextSize = 22,
			Parent = card,
		})
		local status = label({
			Position = UDim2.fromOffset(56, 32),
			Size = UDim2.new(1, -200, 0, 22),
			Text = "",
			TextXAlignment = Enum.TextXAlignment.Left,
			MaxTextSize = 17,
			Parent = card,
		})
		local button = Components.button({
			Text = Format.money(def.price),
			Size = UDim2.fromOffset(130, 48),
			AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.fromScale(1, 0.5),
			Parent = card,
		}, function()
			buyPotion:FireServer(def.id)
		end)
		table.insert(rows, { def = def, status = status, button = button })
	end

	State.changed:Connect(refresh)
	State.cashChanged:Connect(refresh)
	task.spawn(function()
		while true do
			if UIController.isOpen("Potions") then
				refresh()
			end
			task.wait(1)
		end
	end)
end

return PotionsController
