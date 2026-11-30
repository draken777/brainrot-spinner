--!strict
-- Rolling animation after a dice roll: the dice's brainrots spin in 3D in the middle of the screen
-- on a soft glow, switching faster then slower, and land on the one the server picked. Each shows
-- its "1 in N" odds above and its name below. Two round buttons above the hotbar are always there:
-- AUTO (keep rolling the dice you hold) and HIDE (show results as a short message instead); they
-- live in RollButtons. How each rarity lands is tuned in Config/RollReveal.
-- Landing effects (flash, confetti, sparkles) go in one layer that is cleared whenever a new roll
-- starts or the popup hides, so nothing from one roll shows up in the next.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Brainrots = require(ReplicatedStorage.Shared.Config.Brainrots)
local Dice = require(ReplicatedStorage.Shared.Config.Dice)
local Economy = require(ReplicatedStorage.Shared.Economy)
local GamePasses = require(ReplicatedStorage.Shared.Config.GamePasses)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Rarities = require(ReplicatedStorage.Shared.Config.Rarities)
local RollReveal = require(ReplicatedStorage.Shared.Config.RollReveal)
local Signal = require(ReplicatedStorage.Shared.Util.Signal)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)
local State = require(script.Parent.Parent.State)
local BrainrotViewport = require(script.Parent.Parent.Ui.BrainrotViewport)
local BigReveal = require(script.Parent.Parent.Ui.BigReveal)
local Components = require(script.Parent.Parent.Ui.Components)
local Effects = require(script.Parent.Parent.Ui.Effects)
local GlowRings = require(script.Parent.Parent.Ui.GlowRings)
local RollButtons = require(script.Parent.RollButtons)
local RollRules = require(script.Parent.RollRules)
local SettingsController = require(script.Parent.SettingsController)
local UIController = require(script.Parent.UIController)

local create, label = Components.create, Components.label

local RollRevealController = {}

-- Rolled unit keys still spinning on screen (key -> how many), so the inventory can keep them out
-- of sight until they're revealed. `revealed` fires when one lands.
RollRevealController.pending = {} :: { [string]: number }
RollRevealController.revealed = Signal.new() :: Signal.Signal<()>

local CARD_WIDTH, CARD_HEIGHT = 260, 280 -- the spinning model's box
local SPIN_SPEED = 1.6 -- model turns, radians per second
-- Middle of the popup: a little high, so the AUTO and HIDE buttons stay clear.
local CENTER = UDim2.fromScale(0.5, 0.42)

local overlay: Frame
local content: Frame
local fxLayer: Frame -- holds the landing effects; cleared between rolls
local stage: Frame
local oddsLabel: TextLabel
local nameLabel: TextLabel
local detailLabel: TextLabel
local popScale: UIScale
local glow: GlowRings.GlowRings
local scale: UIScale
local shown: ViewportFrame? = nil -- one viewport, reused for every brainrot shown
local playId = 0
local bigActive = false -- a fullscreen reveal is on screen
local hidden = false -- HIDE: results as a short message, no popup (this session only)
local orbitCenter, orbitOffset = Vector3.zero, Vector3.new(0, 0, -10) -- the spinning camera's circle

-- The one-line result shown when there's no animation (Auto Skip) or while a big reveal runs.
local function quickResult(key: string, autoSold: boolean)
	local def, variant = Economy.unit(key)
	if not def then
		return
	end
	local name = if variant.id ~= Variants.NORMAL
		then `{variant.displayName} {def.displayName}`
		else def.displayName
	local order = Rarities[def.rarity].order
	if autoSold then
		UIController.toast(`Auto sold {name} for {Format.money(Economy.sellPrice(key))}`, "info")
	else
		UIController.toast(
			`You got a {def.rarity} {name}!`,
			if order >= 3 then "reward" else "success"
		)
	end
	Components.playSound(
		if order >= 4 then "bigWin" elseif order >= 3 then "reward" else "purchase"
	)
end

-- Removes every landing effect and puts the glow back at rest.
local function clearEffects()
	fxLayer:ClearAllChildren()
	glow.reset()
end

local function hideOverlay()
	overlay.Visible = false
	clearEffects()
end

local function show(dice: Dice.DiceDef, def: Brainrots.BrainrotDef, variant: Variants.VariantDef?)
	local viewport = shown
	if viewport then
		BrainrotViewport.setModel(viewport, def, variant)
	else
		viewport = BrainrotViewport.create(
			def,
			stage,
			UDim2.fromScale(0, 0),
			UDim2.fromScale(1, 1),
			variant
		)
		shown = viewport
	end
	local view = viewport :: ViewportFrame
	local model = view:FindFirstChildOfClass("Model")
	local camera = view.CurrentCamera
	if model and camera then
		orbitCenter = model:GetBoundingBox().Position
		orbitOffset = camera.CFrame.Position - orbitCenter
	end
	local special = variant and variant.id ~= Variants.NORMAL
	oddsLabel.Text = RollRules.oneIn(dice, def, variant)
	nameLabel.Text = if variant and special
		then `{variant.displayName} {def.displayName}`
		else def.displayName
	nameLabel.TextColor3 = Color3.new(1, 1, 1)
	-- A quick pop each time it switches.
	popScale.Scale = 0.85
	TweenService:Create(
		popScale,
		TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Scale = 1 }
	):Play()
	glow.setColor(if variant and special then variant.color else Rarities[def.rarity].color)
end

-- The landing effects, stronger and longer the rarer it is (Config/RollReveal Landing).
local function land(style: RollReveal.LandingStyle, color: Color3, fit: number)
	if style.flash > 0 then
		Effects.flash(fxLayer, color, style.flash, style.flashTime)
	end
	local size = workspace.CurrentCamera.ViewportSize
	local pieces = if math.min(size.X, size.Y) <= RollReveal.smallScreen
		then RollReveal.smallScreenPieces
		else 1
	if style.confetti > 0 then
		Effects.confetti(fxLayer, style.confetti * pieces, color)
	end
	if style.sparkles > 0 then
		Effects.sparkles(fxLayer, style.sparkles * pieces, color, CENTER, CARD_HEIGHT * fit)
	end
	glow.burst(style.ringScale, style.ringTime)
	scale.Scale = fit * (1 - style.zoom)
	TweenService:Create(
		scale,
		TweenInfo.new(style.zoomTime, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
		{ Scale = fit }
	):Play()
end

local function play(diceId: string, resultKey: string, autoSold: boolean)
	local dice = Dice.byId[diceId]
	local result, variant = Economy.unit(resultKey)
	if not dice or not result then
		return
	end
	local skip = GamePasses.owns(Players.LocalPlayer, "autoSkip")
		and SettingsController.get("skipAnimation") == true
	if skip or bigActive or hidden then
		quickResult(resultKey, autoSold)
		return
	end
	playId += 1
	local myPlay = playId
	local pending = RollRevealController.pending
	pending[resultKey] = (pending[resultKey] or 0) + 1
	local function reveal()
		pending[resultKey] = if (pending[resultKey] or 0) > 1 then pending[resultKey] - 1 else nil
		RollRevealController.revealed:Fire()
	end
	-- Shrink to fit small screens, like phones.
	local fit = math.min(1, workspace.CurrentCamera.ViewportSize.Y / 760)
	clearEffects() -- the last roll's flash and confetti, if this roll cut it off
	overlay.Visible = true
	detailLabel.Text = `Rolling {dice.displayName}...`
	scale.Scale = fit
	local spin = RollReveal.Spin
	Components.playSound("roll", spin.rollVolume)

	-- Flick through the dice's brainrots, slowing down like a wheel; each tick a little higher.
	local ticks = RollRules.ticks
	local previous: string? = nil
	for index, wait in ticks do
		if myPlay ~= playId then
			break
		end
		previous = RollRules.pick(dice, index, previous, result.id)
		show(dice, Brainrots.byId[previous :: string])
		if overlay.Visible then -- HIDE pressed mid-spin: keep spinning out of sight, but quietly
			local t = if #ticks > 1 then (index - 1) / (#ticks - 1) else 1
			Components.playSound(
				"click",
				spin.tickVolume,
				spin.pitchFrom + (spin.pitchTo - spin.pitchFrom) * t
			)
		end
		task.wait(wait)
	end
	reveal()
	if myPlay ~= playId then
		return
	end

	show(dice, result, variant)
	nameLabel.TextColor3 = if variant.id ~= Variants.NORMAL
		then variant.color
		else Rarities[result.rarity].color
	local multiplier = if State.data then Economy.incomeMultiplier(State.data) else 1
	local special = variant.id ~= Variants.NORMAL
	local prefix = if special then `{variant.displayName} {result.rarity}` else result.rarity
	local incomeText = `+{Format.money(Economy.unitIncome(resultKey) * multiplier)}/s`
	detailLabel.Text = `{prefix}  ·  {incomeText}`
	-- A rare variant celebrates like a rarer brainrot.
	local order = Rarities[result.rarity].order
	if special and variant.chance <= 2.5 then
		order = math.max(order, 4)
	end

	-- Rare enough rolls get the fullscreen reveal instead; players pick the rarity in Settings.
	local from = Rarities[SettingsController.get("revealFrom") :: any]
	if from and order >= from.order and not autoSold then
		hideOverlay()
		bigActive = true
		BigReveal.play(overlay.Parent :: Instance, result, variant, incomeText)
		bigActive = false
		return
	end
	if autoSold then
		detailLabel.Text = `Auto sold for {Format.money(Economy.sellPrice(resultKey))}`
	end
	local style = RollRules.landing(result, variant)
	Components.playSound(
		if order >= 4 then "bigWin" elseif order >= 3 then "reward" else "purchase",
		style.volume,
		style.pitch
	)
	land(style, if special then variant.color else Rarities[result.rarity].color, fit)

	task.wait(style.hold)
	if myPlay == playId then
		hideOverlay()
	end
end

local function pointer(side: number)
	-- A long white spike pointing at the character from the side.
	create("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(0.5, side * (CARD_WIDTH / 2 + 80), 0.5, 0),
		Size = UDim2.fromOffset(150, 10),
		BackgroundColor3 = Color3.new(1, 1, 1),
		Parent = content,
	}, {
		Components.corner(4),
		create("UIGradient", {
			Transparency = NumberSequence.new(
				if side < 0 then 0.8 else 0,
				if side < 0 then 0 else 0.8
			),
		}),
	})
end

local function build()
	local gui = UIController.cashLabel
		and UIController.cashLabel:FindFirstAncestorOfClass("ScreenGui")
	overlay = create("Frame", {
		Name = "RollReveal",
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Visible = false,
		ZIndex = 10,
		Parent = gui,
	})
	-- Everything sits in a centered box so the pop-in scales around the middle of the screen.
	content = create("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = CENTER,
		Size = UDim2.fromOffset(760, 560),
		BackgroundTransparency = 1,
		Parent = overlay,
	})
	scale = create("UIScale", { Parent = content })
	fxLayer = create("Frame", {
		Name = "Effects",
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		ZIndex = 20, -- above the popup, where the flash and confetti always were
		Parent = overlay,
	})

	glow = GlowRings.new(content, CARD_HEIGHT)
	pointer(-1)
	pointer(1)

	stage = create("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(CARD_WIDTH, CARD_HEIGHT),
		BackgroundTransparency = 1,
		Parent = content,
	})
	popScale = create("UIScale", { Parent = stage })
	oddsLabel = label({
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, -30, 0.5, -CARD_HEIGHT / 2 + 6),
		Size = UDim2.fromOffset(260, 56),
		Rotation = -6,
		Text = "",
		MaxTextSize = 50,
		Parent = content,
	})
	Components.textOutline(oddsLabel, 3)
	nameLabel = label({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0.5, CARD_HEIGHT / 2 - 6),
		Size = UDim2.fromOffset(520, 48),
		Text = "",
		MaxTextSize = 44,
		Parent = content,
	})
	Components.textOutline(nameLabel, 3)
	detailLabel = label({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0.5, CARD_HEIGHT / 2 + 44),
		Size = UDim2.fromOffset(420, 30),
		Text = "",
		MaxTextSize = 26,
		Parent = content,
	})
	Components.textOutline(detailLabel, 2)

	-- The camera circles the model, so it turns smoothly the whole time it's on screen.
	RunService.RenderStepped:Connect(function()
		local view = shown
		local camera = view and view.CurrentCamera
		if overlay.Visible and camera then
			local turn = CFrame.Angles(0, os.clock() * SPIN_SPEED, 0)
			camera.CFrame =
				CFrame.lookAt(orbitCenter + turn:VectorToWorldSpace(orbitOffset), orbitCenter)
		end
	end)
end

function RollRevealController.start()
	build()
	RollButtons.build(function(isHidden: boolean)
		hidden = isHidden
		if hidden then
			hideOverlay()
		end
	end)
	SettingsController.addToPanel(
		"revealFrom",
		"Cutscene from",
		Components.Theme.Purple,
		"Rolls this rare or better play the fullscreen cutscene"
	)
	-- Only Auto Skip owners see this one.
	local skipButton = SettingsController.addToPanel(
		"skipAnimation",
		"Skip animation",
		Components.Theme.Blue,
		"Auto Skip pass: show roll results right away"
	)
	local holder = skipButton.Parent :: GuiObject
	local function showSkip()
		holder.Visible = GamePasses.owns(Players.LocalPlayer, "autoSkip")
	end
	Players.LocalPlayer:GetAttributeChangedSignal("Pass_autoSkip"):Connect(showSkip)
	showSkip()
	Net.event("RollResult").OnClientEvent
		:Connect(function(diceId: string, resultKey: string, autoSold: boolean?)
			task.spawn(play, diceId, resultKey, autoSold == true)
		end)
end

return RollRevealController
