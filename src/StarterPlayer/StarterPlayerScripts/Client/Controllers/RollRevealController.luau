--!strict
-- Rolling animation after a dice roll: the dice's brainrots spin in 3D in the middle of the screen
-- on a soft glow, switching faster then slower, and land on the one the server picked. Each shows
-- its "1 in N" odds above and its name below. Two round buttons above the hotbar are always there:
-- AUTO (keep rolling the dice you hold) and HIDE (show results as a short message instead); they
-- live in RollButtons. How each rarity lands is tuned in Config/RollReveal.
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
local RollButtons = require(script.Parent.RollButtons)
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

local overlay: Frame
local content: Frame
local stage: Frame
local oddsLabel: TextLabel
local nameLabel: TextLabel
local detailLabel: TextLabel
local popScale: UIScale
local glow: { Frame } = {}
local glowSize: { UDim2 } = {} -- each ring's resting size and transparency
local glowFade: { number } = {}
local ringTweens: { Tween } = {}
local scale: UIScale
local shown: ViewportFrame? = nil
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

-- How long each spin frame stays up: an ease-out curve from firstTick to lastTick, with as many
-- ticks as fit, scaled to fill the spin exactly. Built once; it never changes.
local spinTicks: { number } = (function()
	local spin = RollReveal.Spin
	local function build(count: number): ({ number }, number)
		local ticks, total = {}, 0
		for i = 1, count do
			local t = if count > 1 then (i - 1) / (count - 1) else 1
			local wait = spin.firstTick + (spin.lastTick - spin.firstTick) * t ^ spin.curve
			ticks[i] = wait
			total += wait
		end
		return ticks, total
	end
	local count = 2
	while true do
		local _, longer = build(count + 1)
		if longer > spin.seconds then
			break
		end
		count += 1
	end
	local ticks, total = build(count)
	for i, wait in ticks do
		ticks[i] = wait * spin.seconds / total
	end
	return ticks
end)()

-- A random brainrot from the dice for spin frame `index`: never the one just shown, and the last
-- frame is never the result, so every tick visibly switches and the landing reads as a change.
local function spinPick(
	dice: Dice.DiceDef,
	index: number,
	previous: string?,
	result: string
): string
	local avoidResult = index == #spinTicks
	local choices = {}
	for _, id in dice.pool do
		if id ~= previous and not (avoidResult and id == result) then
			table.insert(choices, id)
		end
	end
	if #choices == 0 then
		return dice.pool[math.random(1, #dice.pool)] -- a one-brainrot dice: nothing else to show
	end
	return choices[math.random(1, #choices)]
end

-- Chance of one particular brainrot (and variant) from this dice, as "1 in N" (base odds,
-- before luck).
local function oneIn(
	dice: Dice.DiceDef,
	def: Brainrots.BrainrotDef,
	variant: Variants.VariantDef?
): string
	local sameRarity = 0
	for _, id in dice.pool do
		if Brainrots.byId[id].rarity == def.rarity then
			sameRarity += 1
		end
	end
	local percent = (dice.weights[def.rarity] or 0) / math.max(sameRarity, 1)
	if variant and variant.id ~= Variants.NORMAL then
		percent *= variant.chance / 100
	end
	return `1 in {Format.formatNumber(math.max(1, math.floor(100 / percent + 0.5)))}`
end

local function show(dice: Dice.DiceDef, def: Brainrots.BrainrotDef, variant: Variants.VariantDef?)
	if shown then
		shown:Destroy()
	end
	shown =
		BrainrotViewport.create(def, stage, UDim2.fromScale(0, 0), UDim2.fromScale(1, 1), variant)
	local model = shown:FindFirstChildOfClass("Model")
	local camera = shown.CurrentCamera
	if model and camera then
		orbitCenter = model:GetBoundingBox().Position
		orbitOffset = camera.CFrame.Position - orbitCenter
	end
	local color = if variant and variant.id ~= Variants.NORMAL
		then variant.color
		else Rarities[def.rarity].color
	oddsLabel.Text = oneIn(dice, def, variant)
	nameLabel.Text = if variant and variant.id ~= Variants.NORMAL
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
	for _, ring in glow do
		ring.BackgroundColor3 = color
	end
end

-- Stops any ring burst and puts the glow rings back at rest.
local function resetRings()
	for _, tween in ringTweens do
		tween:Cancel()
	end
	table.clear(ringTweens)
	for i, ring in glow do
		ring.Size = glowSize[i]
		ring.BackgroundTransparency = glowFade[i]
	end
end

-- The glow rings burst out quickly and brighter, then ease back to rest.
local function burstRings(style: RollReveal.LandingStyle)
	resetRings()
	local outTime = style.ringTime * 0.35
	for i, ring in glow do
		local rest = glowSize[i]
		local out = TweenService:Create(
			ring,
			TweenInfo.new(outTime, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
			{
				Size = UDim2.fromOffset(
					rest.X.Offset * style.ringScale,
					rest.Y.Offset * style.ringScale
				),
				BackgroundTransparency = glowFade[i] * 0.6,
			}
		)
		local back = TweenService:Create(
			ring,
			TweenInfo.new(
				style.ringTime - outTime,
				Enum.EasingStyle.Sine,
				Enum.EasingDirection.InOut
			),
			{ Size = rest, BackgroundTransparency = glowFade[i] }
		)
		out.Completed:Once(function(state: Enum.PlaybackState)
			if state == Enum.PlaybackState.Completed then
				back:Play()
			end
		end)
		table.insert(ringTweens, out)
		table.insert(ringTweens, back)
		out:Play()
	end
end

-- How the result lands. A variant counts as at least Rare, and a rare one (2.5% or less) as at
-- least Legendary, so special colors always get a flash.
local function landingStyle(def: Brainrots.BrainrotDef, variant: Variants.VariantDef)
	local floor = if variant.id == Variants.NORMAL then 1 elseif variant.chance <= 2.5 then 4 else 2
	if Rarities[def.rarity].order < floor then
		for rarity, info in Rarities do
			if info.order == floor then
				return RollReveal.Landing[rarity]
			end
		end
	end
	return RollReveal.Landing[def.rarity]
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
	overlay.Visible = true
	detailLabel.Text = `Rolling {dice.displayName}...`
	scale.Scale = fit
	resetRings()
	local spin = RollReveal.Spin
	Components.playSound("roll", spin.rollVolume)

	-- Flick through the dice's brainrots, slowing down like a wheel; each tick a little higher.
	local previous: string? = nil
	for index, wait in spinTicks do
		if myPlay ~= playId then
			break
		end
		previous = spinPick(dice, index, previous, result.id)
		show(dice, Brainrots.byId[previous :: string])
		if overlay.Visible then -- HIDE pressed mid-spin: keep spinning out of sight, but quietly
			local t = if #spinTicks > 1 then (index - 1) / (#spinTicks - 1) else 1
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
		overlay.Visible = false
		bigActive = true
		BigReveal.play(overlay.Parent :: Instance, result, variant, incomeText)
		bigActive = false
		return
	end
	if autoSold then
		detailLabel.Text = `Auto sold for {Format.money(Economy.sellPrice(resultKey))}`
	end
	-- The landing, stronger and longer the rarer it is (Config/RollReveal Landing).
	local color = if special then variant.color else Rarities[result.rarity].color
	local style = landingStyle(result, variant)
	Components.playSound(
		if order >= 4 then "bigWin" elseif order >= 3 then "reward" else "purchase",
		style.volume,
		style.pitch
	)
	if style.flash > 0 then
		Effects.flash(overlay, color, style.flash, style.flashTime)
	end
	if order >= 4 then
		Effects.confetti(overlay, if order >= 6 then 70 else 40, color)
	end
	burstRings(style)
	scale.Scale = fit * (1 - style.zoom)
	TweenService:Create(
		scale,
		TweenInfo.new(style.zoomTime, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
		{ Scale = fit }
	):Play()

	task.wait(style.hold)
	if myPlay == playId then
		overlay.Visible = false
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
		Position = UDim2.fromScale(0.5, 0.42), -- a little high, so the AUTO and HIDE buttons stay clear
		Size = UDim2.fromOffset(760, 560),
		BackgroundTransparency = 1,
		Parent = overlay,
	})
	scale = create("UIScale", { Parent = content })

	-- A soft glow behind the character: stacked circles, fainter as they grow.
	for i, transparency in { 0.55, 0.7, 0.85 } do
		local size = CARD_HEIGHT * (0.6 + i * 0.25)
		glowSize[i] = UDim2.fromOffset(size, size)
		glowFade[i] = transparency
		table.insert(
			glow,
			create("Frame", {
				AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromScale(0.5, 0.5),
				Size = glowSize[i],
				BackgroundTransparency = transparency,
				Parent = content,
			}, { create("UICorner", { CornerRadius = UDim.new(0.5, 0) }) }) -- stays round as it grows
		)
	end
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
			overlay.Visible = false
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
