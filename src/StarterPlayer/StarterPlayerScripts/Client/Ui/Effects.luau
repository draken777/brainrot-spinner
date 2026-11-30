--!strict
-- Short 2D screen effects: a colored flash, falling confetti and a sparkle burst. All are frames
-- (ParticleEmitters don't render in a ScreenGui), each plays once, and each cleans itself up.
local TweenService = game:GetService("TweenService")

local Components = require(script.Parent.Components)

local create = Components.create

local Effects = {}

-- Hard cap on pieces in one burst, lower on small screens (phones).
local MAX_PIECES, MAX_PIECES_SMALL, SMALL_SCREEN = 100, 50, 500
local SPARKLE_LIFE = 0.9 -- the longest a sparkle lives; the whole burst is gone after this
local WHITE = Color3.new(1, 1, 1)

local function limit(count: number): number
	local camera = workspace.CurrentCamera
	local small = camera ~= nil
		and math.min(camera.ViewportSize.X, camera.ViewportSize.Y) <= SMALL_SCREEN
	return math.clamp(math.floor(count), 0, if small then MAX_PIECES_SMALL else MAX_PIECES)
end

local CONFETTI_COLORS = {
	Color3.fromRGB(255, 90, 170),
	Color3.fromRGB(255, 200, 60),
	Color3.fromRGB(80, 150, 255),
	Color3.fromRGB(70, 200, 110),
	Color3.fromRGB(160, 100, 255),
}

-- A full-screen flash of `color` that fades out. `strength` is its peak opacity (default 0.65),
-- `seconds` how long the fade takes (default 0.5).
function Effects.flash(parent: Instance, color: Color3, strength: number?, seconds: number?)
	local frame = create("Frame", {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = color,
		BackgroundTransparency = 1 - math.clamp(strength or 0.65, 0, 1),
		ZIndex = 20,
		Parent = parent,
	})
	local tween = TweenService:Create(
		frame,
		TweenInfo.new(seconds or 0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ BackgroundTransparency = 1 }
	)
	tween.Completed:Once(function()
		frame:Destroy()
	end)
	tween:Play()
end

-- Confetti pieces that fall and spin from the top of the screen. `count` is capped (lower on phones).
function Effects.confetti(parent: Instance, count: number, accent: Color3?)
	for _ = 1, limit(count) do
		local color = if accent and math.random() < 0.4
			then accent
			else CONFETTI_COLORS[math.random(1, #CONFETTI_COLORS)]
		local x = math.random()
		local piece = create("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(x, -0.05),
			Size = UDim2.fromOffset(math.random(8, 14), math.random(14, 22)),
			Rotation = math.random(0, 360),
			BackgroundColor3 = color,
			ZIndex = 21,
			Parent = parent,
		})
		local seconds = 1.6 + math.random() * 1.2
		local tween = TweenService:Create(
			piece,
			TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
			{
				Position = UDim2.fromScale(x + (math.random() - 0.5) * 0.3, 1.05),
				Rotation = piece.Rotation + math.random(-540, 540),
			}
		)
		tween.Completed:Once(function()
			piece:Destroy()
		end)
		task.delay(math.random() * 0.4, function()
			if piece.Parent then -- not cleared away before it started
				tween:Play()
			end
		end)
	end
end

-- A one-shot burst of light sparkles flying out from `center` up to `radius` pixels, shrinking
-- and fading. Nothing loops: every piece is destroyed after SPARKLE_LIFE.
function Effects.sparkles(
	parent: Instance,
	count: number,
	color: Color3,
	center: UDim2,
	radius: number
)
	local pieces: { Frame } = {}
	for _ = 1, limit(count) do
		local size = math.random(6, 14)
		local angle = math.random() * math.pi * 2
		local reach = radius * (0.5 + math.random() * 0.5)
		local life = SPARKLE_LIFE * (0.5 + math.random() * 0.5)
		local piece = create("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = center,
			Size = UDim2.fromOffset(size, size),
			Rotation = 45, -- a diamond
			BackgroundColor3 = if math.random() < 0.5 then WHITE else color:Lerp(WHITE, 0.4),
			BorderSizePixel = 0,
			ZIndex = 22,
			Parent = parent,
		})
		table.insert(pieces, piece)
		TweenService
			:Create(piece, TweenInfo.new(life, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), {
				Position = center
					+ UDim2.fromOffset(math.cos(angle) * reach, math.sin(angle) * reach),
				Size = UDim2.fromOffset(size * 0.3, size * 0.3),
				Rotation = 45 + math.random(-90, 90),
			})
			:Play()
		TweenService:Create(
			piece,
			TweenInfo.new(life, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
			{ BackgroundTransparency = 1 }
		):Play()
	end
	task.delay(SPARKLE_LIFE, function()
		for _, piece in pieces do
			piece:Destroy()
		end
	end)
end

-- Pops a GUI object in: starts small and springs to full size.
function Effects.popIn(target: GuiObject)
	local scale = target:FindFirstChildOfClass("UIScale") or create("UIScale", { Parent = target })
	scale.Scale = 0.85
	TweenService:Create(
		scale,
		TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
		{ Scale = 1 }
	):Play()
end

return Effects
