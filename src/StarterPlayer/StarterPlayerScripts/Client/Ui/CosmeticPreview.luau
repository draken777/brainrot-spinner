--!strict
-- A small 2D picture of a cosmetic for its shop card (ViewportFrames can't show trails or
-- particles): a trail is a ribbon of its colors fading toward the tail; an aura is a soft glow
-- with a few colored sparks around it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cosmetics = require(ReplicatedStorage.Shared.Config.Cosmetics)
local Components = require(script.Parent.Components)

local create = Components.create

local SPARKS = 6

local function trail(box: Frame, look: Cosmetics.TrailLook)
	create("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1.1, 0.34),
		Rotation = -28,
		BackgroundColor3 = Color3.new(1, 1, 1),
		BorderSizePixel = 0,
		Parent = box,
	}, {
		Components.corner(8),
		-- Left is the player's end, the tail fades out to the right.
		create("UIGradient", {
			Color = Cosmetics.sequence(look.colors),
			Transparency = NumberSequence.new(0, 0.9),
		}),
	})
end

local function aura(box: Frame, look: Cosmetics.AuraLook)
	create("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(0.8, 0.8),
		BackgroundColor3 = look.colors[1],
		BackgroundTransparency = 0.6,
		Parent = box,
	}, { create("UICorner", { CornerRadius = UDim.new(0.5, 0) }) })
	for i = 1, SPARKS do
		local angle = (i / SPARKS) * math.pi * 2
		local radius = if i % 2 == 0 then 0.36 else 0.26
		local size = if i % 2 == 0 then 7 else 5
		create("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(
				0.5 + math.cos(angle) * radius,
				0.5 + math.sin(angle) * radius
			),
			Size = UDim2.fromOffset(size, size),
			Rotation = 45,
			BackgroundColor3 = look.colors[(i - 1) % #look.colors + 1],
			BorderSizePixel = 0,
			Parent = box,
		})
	end
end

-- Draws `def` in a square box of `size` pixels inside `parent`.
local function create_(def: Cosmetics.CosmeticDef, parent: Instance, size: number): Frame
	local box = create("Frame", {
		Name = "Preview",
		Size = UDim2.fromOffset(size, size),
		BackgroundColor3 = Color3.fromRGB(28, 22, 48),
		ClipsDescendants = true,
		Parent = parent,
	}, { Components.corner(10) })
	if def.trail then
		trail(box, def.trail)
	elseif def.aura then
		aura(box, def.aura)
	end
	return box
end

return { create = create_ }
