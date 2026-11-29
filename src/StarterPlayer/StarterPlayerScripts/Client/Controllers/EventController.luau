--!strict
-- Shows the running luck event (set by the server's EventService): a banner with a countdown in
-- the right side above the Robux button, and the whole map tinted in the event's color (Rainbow cycles through colors).
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Format = require(ReplicatedStorage.Shared.Util.Format)
local LuckEvents = require(ReplicatedStorage.Shared.Config.LuckEvents)
local UiStyle = require(ReplicatedStorage.Shared.Config.UiStyle)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local create, label = Components.create, Components.label

local EventController = {}

local FADE = TweenInfo.new(1.5)
local WHITE = Color3.new(1, 1, 1)

local banner: Frame
local title: TextLabel
local timer: TextLabel
local stroke: UIStroke
local tint: ColorCorrectionEffect

local function current(): LuckEvents.LuckEventDef?
	local variant = ReplicatedStorage:GetAttribute("LuckEvent")
	return if type(variant) == "string" then LuckEvents.byVariant[variant] else nil
end

local function refresh()
	local def = current()
	banner.Visible = def ~= nil
	if not def then
		TweenService:Create(tint, FADE, { TintColor = WHITE }):Play()
		return
	end
	local variant = Variants.byId[def.variant]
	title.Text = `{string.upper(def.displayName)} EVENT`
	title.TextColor3 = variant.color
	stroke.Color = variant.color
	if not variant.rainbow then
		TweenService:Create(tint, FADE, { TintColor = def.tint }):Play()
	end
end

local function tick()
	local def = current()
	if not def then
		return
	end
	local ends = ReplicatedStorage:GetAttribute("LuckEventEnds")
	local left = if type(ends) == "number" then ends - workspace:GetServerTimeNow() else 0
	local variant = Variants.byId[def.variant]
	timer.Text = `{variant.displayName} chance x{def.multiplier}  ·  {Format.duration(left)}`
	if variant.rainbow then
		local color = Color3.fromHSV((os.clock() * 0.15) % 1, 0.3, 1)
		tint.TintColor = color
		title.TextColor3 = Color3.fromHSV((os.clock() * 0.15) % 1, 0.8, 1)
	end
end

function EventController.start()
	banner = create("Frame", {
		Name = "LuckEvent",
		AnchorPoint = UiStyle.Event.AnchorPoint,
		Position = UiStyle.Event.Position,
		Size = UDim2.fromOffset(280, 64),
		BackgroundColor3 = Components.Theme.Background,
		BackgroundTransparency = 0.1,
		Visible = false,
		Parent = UIController.corner(), -- scales with the corner block it sits in
	}, { Components.corner(14) })
	stroke = Components.stroke(WHITE, 3)
	stroke.Parent = banner
	title = label({
		Position = UDim2.fromOffset(8, 4),
		Size = UDim2.new(1, -16, 0, 30),
		Text = "",
		MaxTextSize = 24,
		TextStrokeTransparency = 0.3,
		Parent = banner,
	})
	timer = label({
		Position = UDim2.fromOffset(8, 34),
		Size = UDim2.new(1, -16, 0, 24),
		Text = "",
		TextColor3 = Components.Theme.Text,
		MaxTextSize = 18,
		Parent = banner,
	})

	-- A separate, client-only color layer on top of the map's normal lighting.
	tint = Instance.new("ColorCorrectionEffect")
	tint.Name = "LuckEventTint"
	tint.TintColor = WHITE
	tint.Parent = Lighting

	ReplicatedStorage:GetAttributeChangedSignal("LuckEvent"):Connect(refresh)
	refresh()
	local elapsed = 0
	RunService.Heartbeat:Connect(function(dt: number)
		elapsed += dt
		if elapsed >= 0.1 then
			elapsed = 0
			tick()
		end
	end)
end

return EventController
