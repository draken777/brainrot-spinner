--!strict
-- Fullscreen reveal for big rolls: the screen fills with the rarity's color and spinning light
-- rays, the character shows as a dark shape first, then pops into full color with a flash, a
-- jingle and confetti. play() yields until it's done.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Brainrots = require(ReplicatedStorage.Shared.Config.Brainrots)
local Rarities = require(ReplicatedStorage.Shared.Config.Rarities)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)
local BrainrotViewport = require(script.Parent.BrainrotViewport)
local Components = require(script.Parent.Components)
local Effects = require(script.Parent.Effects)

local create, label = Components.create, Components.label

local BigReveal = {}

local SILHOUETTE_SECONDS = 1.8
local SHOW_SECONDS = 2.6
local RAYS = 8
local BLACK = Color3.new(0, 0, 0)
local WOBBLE_FROM, WOBBLE_TO = 1, 4 -- build-up wobble in degrees, at the start and at the end
local WOBBLE_FAST, WOBBLE_SLOW = math.pi * 2 * 9.5, math.pi * 2 * 6 -- radians per second

function BigReveal.play(
	parent: Instance,
	def: Brainrots.BrainrotDef,
	variant: Variants.VariantDef,
	incomeText: string
)
	local special = variant.id ~= Variants.NORMAL
	local color = if special then variant.color else Rarities[def.rarity].color

	local screen = create("Frame", {
		Name = "BigReveal",
		-- Reaches up under Roblox's top bar too, so the whole screen is covered.
		Position = UDim2.fromOffset(0, -80),
		Size = UDim2.new(1, 0, 1, 80),
		BackgroundColor3 = color,
		ZIndex = 30,
		Parent = parent,
	}, {
		create("UIGradient", {
			Color = ColorSequence.new(
				color:Lerp(Color3.new(1, 1, 1), 0.35),
				color:Lerp(BLACK, 0.55)
			),
			Rotation = 90,
		}),
	})

	-- Light rays: long, faint bars turning slowly around the middle.
	local rays = create("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.45),
		Size = UDim2.fromOffset(10, 10),
		BackgroundTransparency = 1,
		ZIndex = 31,
		Parent = screen,
	})
	for i = 1, RAYS do
		create("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromOffset(1600, 40),
			Rotation = i * 180 / RAYS,
			BackgroundColor3 = Color3.new(1, 1, 1),
			BackgroundTransparency = 0.85,
			BorderSizePixel = 0,
			ZIndex = 31,
			Parent = rays,
		})
	end
	local spin = RunService.RenderStepped:Connect(function(dt: number)
		rays.Rotation += dt * 20
	end)

	-- The character, first as a black shape (the viewport is tinted black).
	local viewport = BrainrotViewport.create(
		def,
		screen,
		UDim2.fromScale(0.2, 0.08),
		UDim2.fromScale(0.6, 0.66),
		variant
	)
	viewport.ZIndex = 32
	viewport.ImageColor3 = BLACK
	local scale = create("UIScale", { Scale = 0.8, Parent = viewport })
	local title = label({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.74),
		Size = UDim2.fromScale(0.8, 0.1),
		Text = "???",
		ZIndex = 33,
		TextStrokeTransparency = 0,
		MaxTextSize = 64,
		Parent = screen,
	})
	local subtitle = label({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.85),
		Size = UDim2.fromScale(0.8, 0.06),
		Text = "",
		TextColor3 = color:Lerp(Color3.new(1, 1, 1), 0.6),
		ZIndex = 33,
		TextStrokeTransparency = 0,
		MaxTextSize = 36,
		Parent = screen,
	})

	-- Build-up: the shape slowly grows and wobbles, harder as the reveal gets close. Two sine
	-- waves at different speeds keep it smooth but uneven, like a shake without the jumps.
	Components.playSound("roll", 0.8)
	TweenService:Create(
		scale,
		TweenInfo.new(SILHOUETTE_SECONDS, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
		{ Scale = 1 }
	):Play()
	local elapsed = 0
	while elapsed < SILHOUETTE_SECONDS do
		local t = elapsed / SILHOUETTE_SECONDS
		local degrees = WOBBLE_FROM + (WOBBLE_TO - WOBBLE_FROM) * t * t
		viewport.Rotation = degrees
			* (0.65 * math.sin(elapsed * WOBBLE_FAST) + 0.35 * math.sin(elapsed * WOBBLE_SLOW))
		elapsed += task.wait()
	end
	viewport.Rotation = 0

	-- Reveal.
	viewport.ImageColor3 = Color3.new(1, 1, 1)
	Effects.flash(screen, Color3.new(1, 1, 1))
	Effects.confetti(screen, 50, color)
	Components.playSound("bigWin", 0.9)
	scale.Scale = 1.25
	TweenService:Create(
		scale,
		TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
		{ Scale = 1 }
	):Play()
	title.Text = if special then `{variant.displayName} {def.displayName}` else def.displayName
	title.TextColor3 = Color3.new(1, 1, 1)
	local kind = if special then `{variant.displayName} {def.rarity}` else def.rarity
	subtitle.Text = `{kind}  ·  {incomeText}`

	task.wait(SHOW_SECONDS)
	spin:Disconnect()
	screen:Destroy()
end

return BigReveal
