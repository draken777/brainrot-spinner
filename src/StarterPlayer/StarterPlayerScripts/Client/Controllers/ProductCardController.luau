--!strict
-- Floating Robux product cards in the bottom right (UiStyle.ProductCard.Count of them, side by
-- side): each a big bouncing icon on a pulsing glow, a tilted outlined title, an "OP!" tag and the
-- price. Every few seconds they pop over to the next passes (Config/GamePasses), unowned ones
-- first. Tapping one opens Roblox's purchase window.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local GamePasses = require(ReplicatedStorage.Shared.Config.GamePasses)
local Icons = require(ReplicatedStorage.Shared.Config.Icons)
local UiStyle = require(ReplicatedStorage.Shared.Config.UiStyle)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local create, label = Components.create, Components.label

local ProductCardController = {}

local player = Players.LocalPlayer
local prices: { [string]: string } = {}

-- Passes to show, unowned first, in config order.
local function lineup(): { GamePasses.GamePassDef }
	local unowned, owned = {}, {}
	for _, def in GamePasses.list do
		if def.passId ~= 0 then -- not on sale yet
			table.insert(if GamePasses.owns(player, def.id) then owned else unowned, def)
		end
	end
	for _, def in owned do
		table.insert(unowned, def)
	end
	return unowned
end

type Card = { def: GamePasses.GamePassDef?, paint: () -> (), show: (GamePasses.GamePassDef) -> () }

-- One glowing card in its own slot of `holder`, counted from the right. Tapping it opens Roblox's
-- purchase window.
local function makeCard(holder: Frame, slot: number, width: number, gap: number): Card
	local frame = create("Frame", {
		Name = `Card{slot}`,
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -(slot - 1) * (width + gap), 0, 0),
		Size = UDim2.new(0, width, 1, 0),
		BackgroundTransparency = 1,
		Parent = holder,
	})
	-- Everything sits in one invisible button so the whole card is tappable.
	local card = create("TextButton", {
		Name = "Card",
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Text = "",
		Parent = frame,
	})
	local pop = create("UIScale", { Parent = card })
	local glow = create("Frame", {
		Name = "Glow",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.42),
		Size = UDim2.fromScale(0.8, 0.8),
		BackgroundColor3 = Theme.Yellow,
		BackgroundTransparency = 0.6,
		Parent = card,
	}, { create("UICorner", { CornerRadius = UDim.new(0.5, 0) }) })
	local glowStroke = create(
		"UIStroke",
		{ Color = Theme.Yellow, Thickness = 6, Transparency = 0.4, Parent = glow }
	)
	local icon = create("ImageLabel", {
		Name = "Icon",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.42),
		Size = UDim2.fromScale(0.62, 0.62),
		BackgroundTransparency = 1,
		ScaleType = Enum.ScaleType.Fit,
		Parent = card,
	})
	local title = label({
		Name = "Title",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.74),
		Size = UDim2.fromScale(1, 0.24),
		Rotation = -6,
		Text = "",
		TextColor3 = Theme.Yellow,
		MaxTextSize = 30,
		Parent = card,
	})
	Components.textOutline(title, 3)
	local tag = create("Frame", {
		AnchorPoint = Vector2.new(0, 0),
		Position = UDim2.fromScale(0.02, 0.04),
		Size = UDim2.fromScale(0.36, 0.17),
		Rotation = -12,
		BackgroundColor3 = Theme.Red,
		Parent = card,
	}, {
		Components.corner(8),
		Components.stroke(Theme.Outline, 3),
	})
	local tagText =
		label({ Size = UDim2.fromScale(1, 1), Text = "OP!", MaxTextSize = 20, Parent = tag })
	Components.textOutline(tagText, 2)
	local priceRow = create("Frame", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.86),
		Size = UDim2.fromScale(0.9, 0.16),
		BackgroundTransparency = 1,
		Parent = card,
	})
	create("ImageLabel", {
		Size = UDim2.fromScale(0.22, 1),
		SizeConstraint = Enum.SizeConstraint.RelativeYY,
		BackgroundTransparency = 1,
		Image = Icons.robux or "",
		ScaleType = Enum.ScaleType.Fit,
		Parent = priceRow,
	})
	local price = label({
		Position = UDim2.fromScale(0.24, 0),
		Size = UDim2.fromScale(0.76, 1),
		Text = "",
		TextColor3 = Theme.Cash,
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = 24,
		Parent = priceRow,
	})
	Components.textOutline(price, 2)

	local self: Card
	self = {
		def = nil,
		paint = function()
			local def = self.def
			if not def then
				return
			end
			icon.Image = Icons[def.id] or ""
			title.Text = def.displayName
			glow.BackgroundColor3 = def.color
			glowStroke.Color = def.color
			local owned = GamePasses.owns(player, def.id)
			tag.Visible = not owned
			price.Text = if owned then "OWNED" elseif prices[def.id] then prices[def.id] else "Robux"
		end,
		show = function(def: GamePasses.GamePassDef)
			self.def = def
			self.paint()
			pop.Scale = 0.6
			TweenService:Create(
				pop,
				TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
				{ Scale = 1 }
			):Play()
		end,
	}

	card.Activated:Connect(function()
		local def = self.def
		if def and not GamePasses.owns(player, def.id) then
			Components.playSound("click")
			MarketplaceService:PromptGamePassPurchase(player, def.passId)
		end
	end)

	-- Bounce, wobble and pulse, each card a little out of step with the others.
	local offset = slot * 0.7
	RunService.RenderStepped:Connect(function()
		if not holder.Visible then
			return -- hidden when there's nothing to sell
		end
		local t = os.clock() + offset
		icon.Position = UDim2.fromScale(0.5, 0.42 - math.abs(math.sin(t * 3)) * 0.06)
		icon.Rotation = math.sin(t * 1.5) * 8
		local pulse = (math.sin(t * 4) + 1) / 2
		glow.BackgroundTransparency = 0.45 + pulse * 0.3
		glow.Size = UDim2.fromScale(0.74 + pulse * 0.1, 0.74 + pulse * 0.1)
		glowStroke.Transparency = 0.2 + pulse * 0.5
	end)
	return self
end

function ProductCardController.start()
	local style = UiStyle.ProductCard
	local width = style.Size.X.Offset
	local holder = create("Frame", {
		Name = "ProductCards",
		AnchorPoint = style.AnchorPoint,
		Position = style.Position,
		Size = UDim2.fromOffset(
			width * style.Count + style.Gap * (style.Count - 1),
			style.Size.Y.Offset
		),
		BackgroundTransparency = 1,
		Parent = UIController.screen(),
	})
	UIController.scaleWithScreen(holder)

	local cards: { Card } = {}
	for slot = 1, style.Count do
		table.insert(cards, makeCard(holder, slot, width, style.Gap))
	end
	local function paintAll()
		for _, card in cards do
			card.paint()
		end
	end

	-- Each swap moves every card on to the next passes, so two cards never show the same one.
	local index = 0
	local function nextProducts()
		local list = lineup()
		if #list == 0 then
			holder.Visible = false
			return
		end
		for slot, card in cards do
			card.show(list[(index + slot - 1) % #list + 1])
		end
		index = (index + #cards) % #list
	end

	for _, def in GamePasses.list do
		player:GetAttributeChangedSignal(`Pass_{def.id}`):Connect(paintAll)
		task.spawn(function()
			local ok, info = pcall(
				MarketplaceService.GetProductInfo,
				MarketplaceService,
				def.passId,
				Enum.InfoType.GamePass
			)
			if ok and type(info) == "table" and info.PriceInRobux then
				prices[def.id] = tostring(info.PriceInRobux)
				paintAll()
			end
		end)
	end

	nextProducts()
	task.spawn(function()
		while true do
			task.wait(style.SwapSeconds)
			nextProducts()
		end
	end)
end

return ProductCardController
