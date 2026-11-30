--!strict
-- Cosmetics panel (left menu button): buy trails and auras with gems, equip one of each. The
-- server checks every buy and equip and draws the effects on the character; this only shows the
-- shop and sends requests.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cosmetics = require(ReplicatedStorage.Shared.Config.Cosmetics)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Icons = require(ReplicatedStorage.Shared.Config.Icons)
local Net = require(ReplicatedStorage.Shared.Net)
local Rarities = require(ReplicatedStorage.Shared.Config.Rarities)
local State = require(script.Parent.Parent.State)
local Components = require(script.Parent.Parent.Ui.Components)
local CosmeticPreview = require(script.Parent.Parent.Ui.CosmeticPreview)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local create, label = Components.create, Components.label

local CosmeticsController = {}

local TABS: { { category: Cosmetics.Category, title: string } } = {
	{ category = "trail", title = "Trails" },
	{ category = "aura", title = "Auras" },
}
local CARD_HEIGHT = 72
local PREVIEW = 56
local TEXT_LEFT = PREVIEW + 8 -- where the name and status start
local GEM = 20 -- gem icon before the price

type Row = {
	def: Cosmetics.CosmeticDef,
	card: Frame,
	status: TextLabel,
	gemIcon: ImageLabel,
	button: TextButton,
}

local buyRemote = Net.event("BuyCosmetic")
local equipRemote = Net.event("EquipCosmetic")
local rows: { Row } = {}
local tabButtons: { [Cosmetics.Category]: TextButton } = {}
local current: Cosmetics.Category = "trail"

local function refresh()
	local data = State.data
	local owned = if data and data.cosmetics then data.cosmetics.owned else {}
	local equipped = if data and data.cosmetics then data.cosmetics.equipped else {}
	local gems = if data then data.gems else 0
	for _, row in rows do
		local def = row.def
		row.card.Visible = def.category == current
		local isEquipped = equipped[def.category] == def.id
		local isOwned = owned[def.id] == true
		row.gemIcon.Visible = not isOwned
		-- The price sits right of the gem icon; Owned / EQUIPPED start at the left edge.
		local left = if isOwned then TEXT_LEFT else TEXT_LEFT + GEM + 4
		row.status.Position = UDim2.new(0, left, 0.55, 0)
		row.status.Size = UDim2.new(0.64, -left, 0.45, 0)
		if isEquipped then
			row.status.Text = "EQUIPPED"
			row.status.TextColor3 = Theme.Green
			row.button.Text = "Unequip"
			row.button.BackgroundColor3 = Theme.Blue
		elseif isOwned then
			row.status.Text = "Owned"
			row.status.TextColor3 = Theme.Muted
			row.button.Text = "Equip"
			row.button.BackgroundColor3 = Theme.Purple
		else
			row.status.Text = Format.formatNumber(def.gemPrice)
			row.status.TextColor3 = Theme.Text
			row.button.Text = "Buy"
			row.button.BackgroundColor3 = if gems >= def.gemPrice
				then Theme.Green
				else Theme.Disabled
		end
	end
	for category, button in tabButtons do
		button.BackgroundColor3 = if category == current then Theme.Accent else Theme.Card
	end
end

local function onClick(def: Cosmetics.CosmeticDef)
	local data = State.data
	if not (data and data.cosmetics) then
		return
	end
	if data.cosmetics.equipped[def.category] == def.id then
		equipRemote:FireServer(def.category, nil)
	elseif data.cosmetics.owned[def.id] then
		equipRemote:FireServer(def.category, def.id)
	else
		buyRemote:FireServer(def.id) -- the server checks the gems and says so if short
	end
end

local function buildTabs(content: ScrollingFrame)
	local bar = create("Frame", {
		LayoutOrder = 0,
		Size = UDim2.new(1, -8, 0, 40),
		BackgroundTransparency = 1,
		Parent = content,
	}, {
		create("UIListLayout", {
			FillDirection = Enum.FillDirection.Horizontal,
			HorizontalAlignment = Enum.HorizontalAlignment.Center,
			Padding = UDim.new(0, 8),
		}),
	})
	for _, tab in TABS do
		tabButtons[tab.category] = Components.button({
			Text = tab.title,
			Color = Theme.Card,
			Size = UDim2.new(0.5, -4, 1, 0),
			MaxTextSize = 22,
			Parent = bar,
		}, function()
			current = tab.category
			refresh()
		end)
	end
end

local function buildCard(content: ScrollingFrame, def: Cosmetics.CosmeticDef, order: number)
	local card = Components.card(content, order, CARD_HEIGHT)
	CosmeticPreview.create(def, card, PREVIEW)
	local rarityColor = Rarities[def.rarity].color
	label({
		Position = UDim2.fromOffset(TEXT_LEFT, 0),
		Size = UDim2.new(0.64, -TEXT_LEFT, 0.55, 0),
		RichText = true,
		Text = `{def.displayName} <font color="#{rarityColor:ToHex()}">{def.rarity}</font>`,
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = 20,
		Parent = card,
	})
	local status = label({
		Position = UDim2.new(0, TEXT_LEFT, 0.55, 0),
		Size = UDim2.new(0.64, -TEXT_LEFT, 0.45, 0),
		Text = "",
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = 18,
		Parent = card,
	})
	local gemIcon = create("ImageLabel", {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, TEXT_LEFT, 0.775, 0), -- middle of the status line
		Size = UDim2.fromOffset(GEM, GEM),
		BackgroundTransparency = 1,
		Image = Icons.gems or "",
		ScaleType = Enum.ScaleType.Fit,
		Parent = card,
	})
	local button = Components.button({
		Size = UDim2.new(0.34, 0, 0, 44),
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.fromScale(1, 0.5),
		MaxTextSize = 20,
		Parent = card,
	}, function()
		onClick(def)
	end)
	table.insert(
		rows,
		{ def = def, card = card, status = status, gemIcon = gemIcon, button = button }
	)
end

function CosmeticsController.start()
	local content = UIController.addPanel("Cosmetics", "Cosmetics", Theme.Accent, refresh)
	buildTabs(content)
	label({
		LayoutOrder = 1,
		Size = UDim2.new(1, -8, 0, 22),
		Text = "Looks only, paid with gems. Wear one trail and one aura; everyone sees them.",
		TextColor3 = Theme.Muted,
		MaxTextSize = 15,
		Parent = content,
	})
	for i, def in Cosmetics.list do
		buildCard(content, def, i + 1)
	end
	State.changed:Connect(refresh)
	refresh()
end

return CosmeticsController
