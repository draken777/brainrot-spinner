--!strict
-- Upgrades menu: one row per upgrade with its level, effect and price.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Upgrades = require(ReplicatedStorage.Shared.Config.Upgrades)
local State = require(script.Parent.Parent.State)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local label = Components.label

local UpgradeController = {}

type Row = { def: Upgrades.UpgradeDef, levelLabel: TextLabel, button: TextButton }

local rows: { Row } = {}
local buyRemote = Net.event("BuyUpgrade")

local function levelOf(id: string): number
	return if State.data then State.data.upgrades[id] or 0 else 0
end

local function refresh()
	local gems = if State.data then State.data.gems else 0
	for _, row in rows do
		local level = levelOf(row.def.id)
		row.levelLabel.Text = `Lv {level}/{row.def.maxLevel}  ·  {row.def.description}`
		if level >= row.def.maxLevel then
			row.button.Text = "MAX"
			row.button.BackgroundColor3 = Theme.Purple
		else
			local cost = Upgrades.costFor(row.def, level)
			row.button.Text = `{cost} gems`
			row.button.BackgroundColor3 = if gems >= cost then Theme.Green else Theme.Disabled
		end
	end
end

function UpgradeController.start()
	local content = UIController.addPanel("Upgrades", "Upgrades", Theme.Blue)
	label({
		LayoutOrder = 0,
		Size = UDim2.new(1, -8, 0, 22),
		Text = "Upgrades cost gems. Get gems by finding new brainrots and colors for your Index. They stay after rebirth!",
		TextColor3 = Theme.Muted,
		MaxTextSize = 15,
		Parent = content,
	})
	for i, def in Upgrades.list do
		local card = Components.card(content, i, 64)
		label({
			Size = UDim2.new(0.62, 0, 0.55, 0),
			Text = def.displayName,
			TextXAlignment = Enum.TextXAlignment.Left,
			Parent = card,
		})
		local levelLabel = label({
			Position = UDim2.fromScale(0, 0.55),
			Size = UDim2.new(0.62, 0, 0.45, 0),
			Text = "",
			TextColor3 = Theme.Muted,
			TextXAlignment = Enum.TextXAlignment.Left,
			MaxTextSize = 18,
			Parent = card,
		})
		local button = Components.button({
			Size = UDim2.new(0.34, 0, 1, 0),
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.fromScale(1, 0),
			Parent = card,
		}, function()
			buyRemote:FireServer(def.id)
		end)
		table.insert(rows, { def = def, levelLabel = levelLabel, button = button })
	end

	State.changed:Connect(refresh)
	refresh()
end

return UpgradeController
