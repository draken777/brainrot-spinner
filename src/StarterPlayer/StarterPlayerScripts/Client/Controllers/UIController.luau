--!strict
-- Builds the HUD (Shop/Base, income and rebirths at the top; cash and gems in the bottom left),
-- the menu grid (top left), the top right corner (Settings and Rewards), the bar above the hotbar, the
-- toast area, and manages menu panels. Positions and sizes come from Config/UiStyle.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Format = require(ReplicatedStorage.Shared.Util.Format)
local Icons = require(ReplicatedStorage.Shared.Config.Icons)
local Rebirth = require(ReplicatedStorage.Shared.Config.Rebirth)
local UiStyle = require(ReplicatedStorage.Shared.Config.UiStyle)
local State = require(script.Parent.Parent.State)
local Components = require(script.Parent.Parent.Ui.Components)
local Effects = require(script.Parent.Parent.Ui.Effects)

local Theme = Components.Theme
local create, label = Components.create, Components.label

type Panel = { frame: Frame, content: ScrollingFrame, onOpen: (() -> ())? }

local UIController = {}

local panels: { [string]: Panel } = {}
local openName: string? = nil
local gui: ScreenGui
local hudGui: ScreenGui
local menu: Frame
local corner: Frame
local topBar: Frame
local bottomBar: Frame
local toastHolder: Frame
local hud: Frame -- the top HUD (Shop/Base and the income line); toasts hang under it
local cashLabel: TextLabel
local menuOrder = 0

-- Menu buttons that sit in a column in the top right corner instead of the menu grid, top to
-- bottom. iconOnly buttons show just their picture (the Settings gear). The free gift button
-- (GiftController) and the multipliers box (MultiplierController) sit left of this column.
local CORNER_BUTTON_SIZE = UiStyle.Corner.ButtonSize
local CORNER_BUTTONS: { [string]: { y: number, iconOnly: boolean } } = {
	Settings = { y = 0, iconOnly = true },
	Rewards = { y = CORNER_BUTTON_SIZE + 8, iconOnly = false },
	Upgrades = { y = 2 * (CORNER_BUTTON_SIZE + 8), iconOnly = false },
}

UIController.cashLabel = nil :: TextLabel?

-- Shrinks or grows a piece of UI with the screen height (see UiStyle.Scale).
local function scaleWithScreen(target: Instance)
	local scale = create("UIScale", { Parent = target })
	local camera = workspace.CurrentCamera
	local function update()
		scale.Scale = math.clamp(camera.ViewportSize.Y / 720, UiStyle.Scale.Min, UiStyle.Scale.Max)
	end
	camera:GetPropertyChangedSignal("ViewportSize"):Connect(update)
	update()
end

UIController.scaleWithScreen = scaleWithScreen

local function buildHud()
	hud = create("Frame", {
		Name = "Hud",
		AnchorPoint = UiStyle.TopBar.AnchorPoint,
		Position = UiStyle.TopBar.Position,
		Size = UDim2.fromOffset(360, 110),
		BackgroundTransparency = 1,
		Parent = hudGui,
	})
	scaleWithScreen(hud)

	-- Cash with gems under it (bottom left by default).
	local style = UiStyle.Money
	local cashSize, gemsSize = style.CashSize, style.GemsSize
	local money = create("Frame", {
		Name = "Money",
		AnchorPoint = style.AnchorPoint,
		Position = style.Position,
		Size = UDim2.fromOffset(
			math.max(cashSize.X.Offset, gemsSize.X.Offset + 8),
			cashSize.Y.Offset + 6 + gemsSize.Y.Offset
		),
		BackgroundTransparency = 1,
		Parent = hudGui,
	})
	scaleWithScreen(money)

	-- Shop, Base and Fusion sit on top, above the cash.
	topBar = create("Frame", {
		Position = UDim2.fromOffset(-30, 0),
		Size = UDim2.new(1, 60, 0, 40),
		BackgroundTransparency = 1,
		Parent = hud,
	}, {
		create("UIListLayout", {
			FillDirection = Enum.FillDirection.Horizontal,
			HorizontalAlignment = Enum.HorizontalAlignment.Center,
			Padding = UDim.new(0, UiStyle.TopBar.Padding),
			SortOrder = Enum.SortOrder.LayoutOrder,
		}),
	})

	-- Big green outlined number, no box.
	local pill = create("Frame", {
		Size = cashSize,
		BackgroundTransparency = 1,
		Parent = money,
	})
	cashLabel = label({
		Size = UDim2.fromScale(1, 1),
		Text = "$0",
		TextColor3 = Theme.Cash,
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = style.CashTextSize,
		Parent = pill,
	})
	Components.textOutline(cashLabel, 4)
	UIController.cashLabel = cashLabel

	local gemsRow = create("Frame", {
		Position = UDim2.fromOffset(8, cashSize.Y.Offset + 6),
		Size = gemsSize,
		BackgroundTransparency = 1,
		Parent = money,
	})
	local iconSize = math.floor((gemsSize.Y.Offset + 6) * style.GemsIconScale)
	create("ImageLabel", {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, -4, 0.5, 0),
		Size = UDim2.fromOffset(iconSize, iconSize),
		BackgroundTransparency = 1,
		Image = Icons.gems or "",
		ScaleType = Enum.ScaleType.Fit,
		Parent = gemsRow,
	})
	local gemsLabel = label({
		Position = UDim2.fromOffset(iconSize + 4, 0),
		Size = UDim2.new(1, -iconSize - 10, 1, 0),
		Text = "0",
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = style.GemsTextSize,
		Parent = gemsRow,
	})
	Components.textOutline(gemsLabel, 3)

	local info = label({
		Position = UDim2.fromOffset(0, 46),
		Size = UDim2.new(1, 0, 0, 30),
		Text = "+$0/s",
		TextColor3 = Theme.Green,
		MaxTextSize = 22,
		Parent = hud,
	})
	Components.textOutline(info)

	local function refresh()
		cashLabel.Text = Format.money(State.cash())
		local rebirths = if State.data then State.data.rebirths else 0
		local gems = if State.data then State.data.gems else 0
		info.Text =
			`+{Format.money(State.income())}/s   ·   Rebirths {rebirths} (x{Rebirth.multiplierFor(
				rebirths
			)})`
		gemsLabel.Text = Format.formatNumber(gems)
	end
	State.cashChanged:Connect(refresh)
	State.changed:Connect(refresh)
	Players.LocalPlayer:GetAttributeChangedSignal("Income"):Connect(refresh)
	refresh()
end

local function buildMenu()
	-- A grid of big square buttons, from the top left down.
	local grid = UiStyle.Menu
	menu = create("Frame", {
		Name = "Menu",
		AnchorPoint = grid.AnchorPoint,
		Position = grid.Position,
		Size = UDim2.fromOffset(grid.Columns * (grid.ButtonSize.X.Offset + grid.Gap), 340),
		BackgroundTransparency = 1,
		Parent = gui,
	}, {
		create("UIGridLayout", {
			CellSize = grid.ButtonSize,
			CellPadding = UDim2.fromOffset(grid.Gap, grid.Gap),
			SortOrder = Enum.SortOrder.LayoutOrder,
			VerticalAlignment = Enum.VerticalAlignment.Top,
		}),
	})
	scaleWithScreen(menu)

	-- Top right, right at the screen's top edge: this ScreenGui keeps the top bar inset, so move
	-- up by it (the right end of Roblox's top bar is empty).
	corner = create("Frame", {
		Name = "Corner",
		AnchorPoint = UiStyle.Corner.AnchorPoint,
		Size = UDim2.fromOffset(290, 400),
		BackgroundTransparency = 1,
		Parent = gui,
	})
	scaleWithScreen(corner)
	-- The inset is 0 until Roblox's top bar has loaded, so follow it.
	local function placeCorner()
		corner.Position = UiStyle.Corner.Position - UDim2.fromOffset(0, GuiService:GetGuiInset().Y)
	end
	GuiService:GetPropertyChangedSignal("TopbarInset"):Connect(placeCorner)
	placeCorner()

	-- Just above the hotbar, for things that go with the dice you hold (the Auto and Hide buttons).
	bottomBar = create("Frame", {
		Name = "BottomBar",
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -74),
		Size = UDim2.fromOffset(170, 76),
		BackgroundTransparency = 1,
		Parent = gui,
	})
	scaleWithScreen(bottomBar)

	-- Inside the top HUD, so it scales with it and stays high, clear of the Auto and Hide buttons.
	toastHolder = create("Frame", {
		Name = "Toasts",
		AnchorPoint = UiStyle.Toasts.AnchorPoint,
		Position = UiStyle.Toasts.Position,
		Size = UDim2.fromOffset(420, 200),
		BackgroundTransparency = 1,
		Parent = hud,
	}, {
		create(
			"UIListLayout",
			{ Padding = UDim.new(0, 6), HorizontalAlignment = Enum.HorizontalAlignment.Center }
		),
	})
end

function UIController.toggle(name: string)
	local target = if openName == name then nil else name
	for panelName, panel in panels do
		panel.frame.Visible = panelName == target
	end
	openName = target
	local panel = target and panels[target]
	if panel then
		Effects.popIn(panel.frame)
		if panel.onOpen then
			panel.onOpen()
		end
	end
end

-- Opens a panel (closing any other), without toggling it shut if it is already open.
function UIController.open(name: string)
	if openName ~= name then
		UIController.toggle(name)
	end
end

function UIController.isOpen(name: string): boolean
	return openName == name
end

-- Adds a button to the bar at the top center of the screen.
function UIController.addTopButton(name: string, color: Color3, onClick: () -> ()): TextButton
	menuOrder += 1
	return Components.button({
		Name = name,
		Text = name,
		Color = color,
		Size = UiStyle.TopBar.ButtonSize,
		LayoutOrder = menuOrder,
		Icon = Icons[name],
		IconSide = "left",
		Parent = topBar,
	}, onClick)
end

-- Adds a square button to the menu grid, or to the top right corner for the names in
-- CORNER_BUTTONS.
function UIController.addButton(name: string, color: Color3, onClick: () -> ()): TextButton
	menuOrder += 1
	local slot = CORNER_BUTTONS[name]
	if slot then
		local button = Components.button({
			Name = name,
			Text = if slot.iconOnly then "" else name,
			Color = color,
			Size = UDim2.fromOffset(CORNER_BUTTON_SIZE, CORNER_BUTTON_SIZE),
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, 0, 0, slot.y),
			MaxTextSize = 16,
			Icon = if slot.iconOnly then nil else Icons[name],
			Parent = corner,
		}, onClick)
		if slot.iconOnly then
			create("ImageLabel", {
				Name = "Icon",
				AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromScale(0.5, 0.5),
				Size = UDim2.fromScale(0.8, 0.8),
				BackgroundTransparency = 1,
				Image = Icons[name] or "",
				ScaleType = Enum.ScaleType.Fit,
				Parent = button,
			})
		end
		return button
	end
	return Components.button({
		Name = name,
		Text = name,
		Color = color,
		LayoutOrder = menuOrder,
		MaxTextSize = 18,
		Icon = Icons[name],
		Parent = menu,
	}, onClick)
end

-- The top right corner frame (scales with the screen), for the free gift button.
function UIController.corner(): Frame
	return corner
end

-- The ScreenGui everything is in, for controllers that place their own frames.
function UIController.screen(): ScreenGui
	return gui
end

-- The bar just above the hotbar.
function UIController.bottomBar(): Frame
	return bottomBar
end

-- Adds a menu button and an empty panel. Returns the panel's scrolling content frame.
-- Pass inMenu = false for panels opened some other way, like the market stalls.
function UIController.addPanel(
	name: string,
	title: string,
	color: Color3,
	onOpen: (() -> ())?,
	inMenu: boolean?
): ScrollingFrame
	if inMenu ~= false then
		UIController.addButton(name, color, function()
			UIController.toggle(name)
		end)
	end

	local frame = create("Frame", {
		Name = name .. "Panel",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UiStyle.Panel.Position,
		Size = UiStyle.Panel.Size,
		BackgroundColor3 = Theme.Panel,
		Visible = false,
		ZIndex = 30, -- above the AUTO/HIDE buttons and the Robux card
		Parent = gui,
	}, {
		Components.corner(16),
		Components.stroke(color, 4),
		create(
			"UISizeConstraint",
			{ MaxSize = UiStyle.Panel.MaxSize, MinSize = Vector2.new(300, 240) }
		),
		create("UIGradient", {
			Rotation = 90,
			Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(170, 165, 200)),
		}),
	})
	label({
		Position = UDim2.fromOffset(16, 8),
		Size = UDim2.new(1, -70, 0, 38),
		Text = title,
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = 30,
		Parent = frame,
	})
	Components.button({
		Text = "X",
		Color = Theme.Red,
		Size = UDim2.fromOffset(40, 40),
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -8, 0, 8),
		Parent = frame,
	}, function()
		UIController.toggle(name)
	end)

	local content = create("ScrollingFrame", {
		Name = "Content",
		Position = UDim2.fromOffset(8, 54),
		Size = UDim2.new(1, -16, 1, -62),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		ScrollBarThickness = 6,
		CanvasSize = UDim2.new(),
		AutomaticCanvasSize = Enum.AutomaticSize.Y,
		Parent = frame,
	}, {
		create("UIListLayout", {
			Padding = UDim.new(0, 8),
			SortOrder = Enum.SortOrder.LayoutOrder,
			HorizontalAlignment = Enum.HorizontalAlignment.Center,
		}),
	})

	panels[name] = { frame = frame, content = content, onOpen = onOpen }
	return content
end

local TOAST_COLORS: { [string]: Color3 } = {
	info = Theme.Blue,
	success = Theme.Green,
	purchase = Theme.Green,
	reward = Theme.Yellow,
	error = Theme.Red,
}

function UIController.toast(text: string, kind: string)
	local toast = create("Frame", {
		Size = UDim2.fromOffset(420, 40),
		BackgroundColor3 = Theme.Background,
		BackgroundTransparency = 0.1,
		Parent = toastHolder,
	}, { Components.corner(12), Components.stroke(TOAST_COLORS[kind] or Theme.Blue, 3) })
	label({
		Size = UDim2.new(1, -16, 1, -8),
		Position = UDim2.fromOffset(8, 4),
		Text = text,
		MaxTextSize = 20,
		Parent = toast,
	})

	local children = toastHolder:GetChildren()
	if #children > 5 then
		for _, child in children do
			if child:IsA("Frame") then
				child:Destroy()
				break
			end
		end
	end
	task.delay(3.5, function()
		if toast.Parent then
			TweenService:Create(toast, TweenInfo.new(0.3), { BackgroundTransparency = 1 }):Play()
			task.wait(0.3)
			toast:Destroy()
		end
	end)
end

function UIController.start()
	gui = create("ScreenGui", {
		Name = "BrainrotUI",
		ResetOnSpawn = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
		Parent = Players.LocalPlayer:WaitForChild("PlayerGui"),
	})
	-- The HUD gets its own screen that reaches under Roblox's top bar, so Shop and Base can sit
	-- at the very top edge (the middle of the top bar is empty).
	hudGui = create("ScreenGui", {
		Name = "BrainrotHud",
		ResetOnSpawn = false,
		IgnoreGuiInset = true,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
		Parent = Players.LocalPlayer:WaitForChild("PlayerGui"),
	})
	buildHud()
	buildMenu()
end

return UIController
