--!strict
-- Robux passes (Config/GamePasses): one Robux button on the right side of the screen opens the
-- Robux Shop menu, with a row per pass showing what it does and its price. Tapping a row opens
-- Roblox's purchase window; the server grants the pass (GamePassService). Owned passes say so.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GamePasses = require(ReplicatedStorage.Shared.Config.GamePasses)
local Icons = require(ReplicatedStorage.Shared.Config.Icons)
local UiStyle = require(ReplicatedStorage.Shared.Config.UiStyle)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local create, label = Components.create, Components.label

local GamePassController = {}

local ROW_HEIGHT = 76
local ROBUX_GREEN = Theme.Robux

local player = Players.LocalPlayer

local function addRow(content: ScrollingFrame, order: number, def: GamePasses.GamePassDef)
	local priceLabel: TextLabel
	local row = Components.button({
		Name = def.id,
		Text = "",
		Color = def.color,
		Size = UDim2.new(1, -8, 0, ROW_HEIGHT),
		LayoutOrder = order,
		Parent = content,
	}, function()
		if not GamePasses.owns(player, def.id) and def.passId ~= 0 then
			MarketplaceService:PromptGamePassPurchase(player, def.passId)
		end
	end)
	local iconSize = ROW_HEIGHT - 12
	create("ImageLabel", {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.fromScale(0, 0.5),
		Size = UDim2.fromOffset(iconSize, iconSize),
		BackgroundTransparency = 1,
		Image = Icons[def.id] or "",
		ScaleType = Enum.ScaleType.Fit,
		Parent = row,
	})
	local textX = iconSize + 6
	label({
		Position = UDim2.fromOffset(textX, 4),
		Size = UDim2.new(0.72, -textX, 0.45, -4),
		Text = def.displayName,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextStrokeTransparency = 0.3,
		MaxTextSize = 24,
		Parent = row,
	})
	label({
		Position = UDim2.new(0, textX, 0.45, 0),
		Size = UDim2.new(0.72, -textX, 0.5, -4),
		Text = def.description,
		TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = Color3.fromRGB(240, 235, 255),
		TextStrokeTransparency = 0.5,
		MaxTextSize = 15,
		Parent = row,
	})
	priceLabel = label({
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.fromScale(1, 0.5),
		Size = UDim2.new(0.26, 0, 0.5, 0),
		Text = "",
		TextColor3 = Color3.fromRGB(255, 245, 200),
		TextStrokeTransparency = 0.3,
		MaxTextSize = 22,
		Parent = row,
	})

	local price: string? = nil
	local function paint()
		if GamePasses.owns(player, def.id) then
			priceLabel.Text = "OWNED"
		else
			priceLabel.Text = if def.passId == 0
				then "Soon"
				elseif price then `R$ {price}`
				else "Robux"
		end
	end
	player:GetAttributeChangedSignal(`Pass_{def.id}`):Connect(paint)
	task.spawn(function()
		local ok, info = pcall(
			MarketplaceService.GetProductInfo,
			MarketplaceService,
			def.passId,
			Enum.InfoType.GamePass
		)
		if ok and type(info) == "table" and info.PriceInRobux then
			price = tostring(info.PriceInRobux)
		end
		paint()
	end)
	paint()
end

function GamePassController.start()
	local content = UIController.addPanel("RobuxShop", "Robux Shop", ROBUX_GREEN, nil, false)
	label({
		LayoutOrder = 0,
		Size = UDim2.new(1, -8, 0, 24),
		Text = "Passes are forever. Tap one to buy it.",
		TextColor3 = Theme.Muted,
		MaxTextSize = 18,
		Parent = content,
	})
	for i, def in GamePasses.list do
		addRow(content, i, def)
	end

	-- The one Robux button (UiStyle.Robux), in the top right corner block.
	local holder = create("Frame", {
		Name = "Robux",
		AnchorPoint = UiStyle.Robux.AnchorPoint,
		Position = UiStyle.Robux.Position,
		Size = UiStyle.Robux.Size,
		BackgroundTransparency = 1,
		Parent = UIController.corner(),
	})
	Components.button({
		Name = "RobuxButton",
		Text = "Robux",
		Color = ROBUX_GREEN,
		Size = UDim2.fromScale(1, 1),
		MaxTextSize = 18,
		Icon = Icons.robux,
		Parent = holder,
	}, function()
		UIController.toggle("RobuxShop")
	end)
end

return GamePassController
