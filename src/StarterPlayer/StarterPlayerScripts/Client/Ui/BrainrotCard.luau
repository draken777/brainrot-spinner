--!strict
-- A collectible-style card for a brainrot: purple card, a border in its rarity color, the
-- character's picture, a rarity tag in the corner (plus a variant tag for colored versions) and
-- the name in bold. The picture is the brainrot's `image` from its config when one is set,
-- otherwise its 3D model.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Brainrots = require(ReplicatedStorage.Shared.Config.Brainrots)
local Rarities = require(ReplicatedStorage.Shared.Config.Rarities)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)
local BrainrotViewport = require(script.Parent.BrainrotViewport)
local Components = require(script.Parent.Components)

local create, label = Components.create, Components.label

local CARD_TOP = Color3.fromRGB(120, 70, 200)
local CARD_BOTTOM = Color3.fromRGB(60, 30, 120)
local LOCKED = Color3.fromRGB(30, 24, 50)

-- Builds a card in `parent`. Pass locked = true for an unknown brainrot (shown as "???").
local function build(
	def: Brainrots.BrainrotDef,
	parent: Instance,
	position: UDim2,
	size: UDim2,
	locked: boolean?,
	variant: Variants.VariantDef?
): Frame
	local rarity = Rarities[def.rarity]
	local special = if variant
			and variant.id ~= Variants.NORMAL
			and not locked
		then variant
		else nil
	local card = create("Frame", {
		Position = position,
		Size = size,
		BackgroundColor3 = Color3.new(1, 1, 1),
		Parent = parent,
	}, {
		Components.corner(12),
		-- The border shows the rarity color, so rarer cards stand out at a glance.
		Components.stroke(if locked then Color3.fromRGB(90, 85, 110) else rarity.color, 3),
		create("UIGradient", {
			Rotation = 90,
			Color = if locked
				then ColorSequence.new(LOCKED)
				else ColorSequence.new(CARD_TOP, CARD_BOTTOM),
		}),
	})

	-- Picture area: the top two thirds.
	local picture = UDim2.new(1, -12, 0.68, -10)
	if locked then
		label({
			Position = UDim2.fromOffset(6, 8),
			Size = picture,
			Text = "?",
			TextColor3 = Color3.fromRGB(120, 110, 150),
			MaxTextSize = 60,
			Parent = card,
		})
	elseif def.image then
		-- A flat picture can't be recolored part by part, so variants just tint it.
		local tint = if special and not special.rainbow
			then Color3.new(1, 1, 1):Lerp(special.color, 0.5)
			else Color3.new(1, 1, 1)
		create("ImageLabel", {
			Position = UDim2.fromOffset(6, 8),
			Size = picture,
			BackgroundTransparency = 1,
			Image = def.image,
			ImageColor3 = tint,
			ScaleType = Enum.ScaleType.Fit,
			Parent = card,
		})
	else
		BrainrotViewport.create(def, card, UDim2.fromOffset(6, 8), picture, special)
	end

	-- Rarity tag, top right.
	local tag = create("Frame", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -4, 0, 4),
		Size = UDim2.new(0.55, 0, 0.1, 0),
		BackgroundColor3 = rarity.color,
		Parent = card,
	}, { Components.corner(6) })
	label({
		Size = UDim2.fromScale(1, 1),
		Text = string.upper(def.rarity),
		TextColor3 = Color3.new(1, 1, 1),
		TextStrokeTransparency = 0.4,
		MaxTextSize = 16,
		Parent = tag,
	})

	-- Variant tag, top left, in the variant's color.
	if special then
		local variantTag = create("Frame", {
			Position = UDim2.fromOffset(4, 4),
			Size = UDim2.new(0.4, 0, 0.1, 0),
			BackgroundColor3 = special.color,
			Parent = card,
		}, { Components.corner(6) })
		if special.rainbow then
			create("UIGradient", {
				Color = ColorSequence.new({
					ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 80, 80)),
					ColorSequenceKeypoint.new(0.5, Color3.fromRGB(80, 255, 120)),
					ColorSequenceKeypoint.new(1, Color3.fromRGB(90, 120, 255)),
				}),
				Parent = variantTag,
			})
		end
		label({
			Size = UDim2.fromScale(1, 1),
			Text = string.upper(special.displayName),
			TextColor3 = Color3.new(1, 1, 1),
			TextStrokeTransparency = 0.3,
			MaxTextSize = 16,
			Parent = variantTag,
		})
	end

	-- Name, bold, along the bottom.
	label({
		Position = UDim2.new(0, 6, 0.68, 0),
		Size = UDim2.new(1, -12, 0.3, -4),
		Text = if locked
			then "???"
			elseif special then `{special.displayName} {def.displayName}`
			else def.displayName,
		TextWrapped = true,
		TextStrokeTransparency = 0,
		MaxTextSize = 30,
		Parent = card,
	})
	return card
end

return { create = build }
