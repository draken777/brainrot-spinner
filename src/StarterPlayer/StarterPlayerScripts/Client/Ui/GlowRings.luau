--!strict
-- The soft glow behind the rolling brainrot: stacked circles, fainter as they grow. They take the
-- rarity color, and burst outward for a moment when a result lands.
local TweenService = game:GetService("TweenService")

local Components = require(script.Parent.Components)

local create = Components.create

local FADES = { 0.55, 0.7, 0.85 } -- transparency of each ring, inner to outer

export type GlowRings = {
	setColor: (color: Color3) -> (),
	burst: (scale: number, seconds: number) -> (),
	reset: () -> (),
}

-- Builds the rings in the middle of `parent`, sized from `baseSize` (the card height).
local function new(parent: Instance, baseSize: number): GlowRings
	local rings: { Frame } = {}
	local sizes: { UDim2 } = {}
	local tweens: { Tween } = {}
	for i, fade in FADES do
		local size = baseSize * (0.6 + i * 0.25)
		sizes[i] = UDim2.fromOffset(size, size)
		rings[i] = create("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = sizes[i],
			BackgroundTransparency = fade,
			Parent = parent,
		}, { create("UICorner", { CornerRadius = UDim.new(0.5, 0) }) }) -- stays round as it grows
	end

	-- Stops any burst and puts the rings back at rest.
	local function reset()
		for _, tween in tweens do
			tween:Cancel()
		end
		table.clear(tweens)
		for i, ring in rings do
			ring.Size = sizes[i]
			ring.BackgroundTransparency = FADES[i]
		end
	end

	-- Out quickly and brighter to `scale` times their size, then ease back, in `seconds` total.
	local function burst(scale: number, seconds: number)
		reset()
		local outTime = seconds * 0.35
		for i, ring in rings do
			local rest = sizes[i]
			local out = TweenService:Create(
				ring,
				TweenInfo.new(outTime, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
				{
					Size = UDim2.fromOffset(rest.X.Offset * scale, rest.Y.Offset * scale),
					BackgroundTransparency = FADES[i] * 0.6,
				}
			)
			local back = TweenService:Create(
				ring,
				TweenInfo.new(seconds - outTime, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut),
				{ Size = rest, BackgroundTransparency = FADES[i] }
			)
			out.Completed:Once(function(state: Enum.PlaybackState)
				if state == Enum.PlaybackState.Completed then
					back:Play()
				end
			end)
			table.insert(tweens, out)
			table.insert(tweens, back)
			out:Play()
		end
	end

	local function setColor(color: Color3)
		for _, ring in rings do
			ring.BackgroundColor3 = color
		end
	end

	return { setColor = setColor, burst = burst, reset = reset }
end

return { new = new }
