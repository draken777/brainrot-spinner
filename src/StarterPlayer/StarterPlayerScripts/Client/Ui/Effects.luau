--!strict
-- Short 2D screen effects: a colored flash and falling confetti. Each cleans itself up.
local TweenService = game:GetService("TweenService")

local Components = require(script.Parent.Components)

local create = Components.create

local Effects = {}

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

-- Confetti pieces that fall and spin from the top of the screen. `count` stays small for phones.
function Effects.confetti(parent: Instance, count: number, accent: Color3?)
	for _ = 1, count do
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
			tween:Play()
		end)
	end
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
