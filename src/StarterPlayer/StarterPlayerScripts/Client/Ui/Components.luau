--!strict
-- Shared look and small UI building blocks so every menu looks the same. Colors and the font
-- come from Config/UiStyle.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Audio = require(ReplicatedStorage.Shared.Config.Audio)
local UiStyle = require(ReplicatedStorage.Shared.Config.UiStyle)

local Colors = UiStyle.Colors
local Theme = {
	Background = Colors.Background,
	Panel = Colors.Panel,
	Card = Colors.Card,
	Accent = Colors.Accent,
	Green = Colors.Green,
	Blue = Colors.Blue,
	Yellow = Colors.Yellow,
	Purple = Colors.Purple,
	Teal = Colors.Teal,
	Red = Colors.Red,
	Disabled = Colors.Disabled,
	Text = Colors.Text,
	Muted = Colors.Muted,
	Robux = Colors.Robux,
	Cash = Colors.Cash,
	Outline = Colors.Outline,
	Font = UiStyle.Font,
}
local BUTTONS = UiStyle.Buttons

local SOUNDS = Audio.Sfx

local Components = { Theme = Theme, soundsOn = true } -- soundsOn: the player's Sound Effects option

function Components.create(
	className: string,
	props: { [string]: any },
	children: { Instance }?
): any
	local instance = Instance.new(className)
	for key, value in props do
		if key ~= "Parent" then
			(instance :: any)[key] = value
		end
	end
	for _, child in children or {} do
		child.Parent = instance
	end
	if props.Parent then
		instance.Parent = props.Parent
	end
	return instance
end

function Components.corner(radius: number): UICorner
	return Components.create("UICorner", { CornerRadius = UDim.new(0, radius) })
end

function Components.stroke(color: Color3, thickness: number): UIStroke
	return Components.create("UIStroke", {
		Color = color,
		Thickness = thickness,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
	})
end

-- A top-to-bottom shine that makes a flat color look like a glossy button: a lighter top half
-- with a sharp edge, then a darker bottom.
function Components.gloss(): UIGradient
	return Components.create("UIGradient", {
		Rotation = 90,
		Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, Color3.new(1, 1, 1)),
			ColorSequenceKeypoint.new(0.46, Color3.fromRGB(245, 245, 245)),
			ColorSequenceKeypoint.new(0.5, Color3.fromRGB(205, 205, 205)),
			ColorSequenceKeypoint.new(1, Color3.fromRGB(165, 165, 165)),
		}),
	})
end

-- A thick dark outline around a label's text (cartoon style).
function Components.textOutline(label: TextLabel, thickness: number?)
	Components.create("UIStroke", {
		Color = Theme.Outline,
		Thickness = thickness or BUTTONS.TextOutline,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual,
		Parent = label,
	})
end

function Components.padding(px: number): UIPadding
	local p = UDim.new(0, px)
	return Components.create(
		"UIPadding",
		{ PaddingTop = p, PaddingBottom = p, PaddingLeft = p, PaddingRight = p }
	)
end

-- `pitch` is the playback speed (1 = normal); higher sounds higher and shorter.
function Components.playSound(name: string, volume: number?, pitch: number?)
	local id = SOUNDS[name]
	if id and Components.soundsOn then
		local sound = Instance.new("Sound")
		sound.SoundId = id
		sound.Volume = volume or 0.5
		sound.PlaybackSpeed = pitch or 1
		SoundService:PlayLocalSound(sound)
		sound:Destroy()
	end
end

function Components.label(props: { [string]: any }): TextLabel
	local defaults: { [string]: any } = {
		BackgroundTransparency = 1,
		Font = Theme.Font,
		TextColor3 = Theme.Text,
		TextScaled = true,
	}
	for key, value in props do
		if key ~= "MaxTextSize" then
			defaults[key] = value
		end
	end
	local label = Components.create("TextLabel", defaults)
	Components.create(
		"UITextSizeConstraint",
		{ MaxTextSize = props.MaxTextSize or 28, Parent = label }
	)
	return label
end

-- Gives an icon button (see below) its picture and its own text label: the icon on top (square
-- menu tiles) or on the left (wide buttons).
local function addIcon(button: TextButton, icon: string, side: string, maxTextSize: number)
	local text = button.Text
	button.Text = ""
	local onLeft = side == "left"
	Components.create("ImageLabel", {
		Name = "Icon",
		AnchorPoint = if onLeft then Vector2.new(0, 0.5) else Vector2.new(0.5, 0),
		Position = if onLeft then UDim2.fromScale(0, 0.5) else UDim2.fromScale(0.5, 0.04),
		Size = if onLeft then UDim2.fromScale(0.85, 0.85) else UDim2.fromScale(0.66, 0.66),
		SizeConstraint = Enum.SizeConstraint.RelativeYY,
		BackgroundTransparency = 1,
		Image = icon,
		ScaleType = Enum.ScaleType.Fit,
		Parent = button,
	})
	local label = Components.label({
		Name = "Label",
		Position = if onLeft then UDim2.new(0, 0, 0, 0) else UDim2.fromScale(0, 0.68),
		Size = if onLeft then UDim2.fromScale(1, 1) else UDim2.fromScale(1, 0.28),
		Text = text,
		MaxTextSize = maxTextSize,
		Parent = button,
	})
	Components.textOutline(label)
	if onLeft then
		-- Leave room for the icon, which is as wide as the button is tall.
		local function fit()
			local iconWidth = button.AbsoluteSize.Y * 0.85
			label.Position = UDim2.fromOffset(iconWidth + 2, 0)
			label.Size = UDim2.new(1, -iconWidth - 2, 1, 0)
		end
		button:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
		fit()
	end
end

-- Sets a button's text, whether it's a plain button or an icon button with its own label.
function Components.setText(button: TextButton, text: string)
	local label = button:FindFirstChild("Label")
	if label and label:IsA("TextLabel") then
		label.Text = text
	else
		button.Text = text
	end
end

-- A rounded button with a squish animation and click sound. Pass Icon (an image) and IconSide
-- ("top" or "left") for a button with a picture.
function Components.button(props: { [string]: any }, onClick: () -> ()): TextButton
	local button = Components.create("TextButton", {
		Name = props.Name or "Button",
		Size = props.Size or UDim2.fromOffset(120, 40),
		Position = props.Position,
		AnchorPoint = props.AnchorPoint,
		LayoutOrder = props.LayoutOrder or 0,
		BackgroundColor3 = props.Color or Theme.Green,
		AutoButtonColor = false,
		Font = Theme.Font,
		Text = props.Text or "",
		TextColor3 = Theme.Text,
		TextStrokeColor3 = Theme.Outline,
		TextStrokeTransparency = 0,
		TextScaled = true,
		Parent = props.Parent,
	}, {
		Components.corner(BUTTONS.Corner),
		Components.stroke(Theme.Outline, BUTTONS.Outline),
		Components.create("UITextSizeConstraint", { MaxTextSize = props.MaxTextSize or 24 }),
		Components.create(
			"UIPadding",
			{ PaddingLeft = UDim.new(0, 6), PaddingRight = UDim.new(0, 6) }
		),
		Components.gloss(),
	})
	if props.Icon then
		addIcon(button, props.Icon, props.IconSide or "top", props.MaxTextSize or 24)
	end
	local scale = Components.create("UIScale", { Parent = button })
	local info = TweenInfo.new(0.08)
	button.MouseButton1Down:Connect(function()
		TweenService:Create(scale, info, { Scale = 0.92 }):Play()
	end)
	button.MouseButton1Up:Connect(function()
		TweenService:Create(scale, info, { Scale = 1 }):Play()
	end)
	button.MouseLeave:Connect(function()
		TweenService:Create(scale, info, { Scale = 1 }):Play()
	end)
	button.Activated:Connect(function()
		Components.playSound("click")
		onClick()
	end)
	return button
end

-- A rounded card row for menu lists.
function Components.card(parent: Instance, order: number, height: number): Frame
	return Components.create("Frame", {
		LayoutOrder = order,
		Size = UDim2.new(1, -8, 0, height),
		BackgroundColor3 = Theme.Card,
		Parent = parent,
	}, {
		Components.corner(10),
		Components.padding(8),
		Components.create("UIGradient", {
			Rotation = 90,
			Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(215, 210, 230)),
		}),
	})
end

-- A thin progress bar; returns the frame and a setter taking 0..1.
function Components.progressBar(parent: Instance, props: { [string]: any }): (Frame, (number) -> ())
	local bar = Components.create("Frame", {
		Size = props.Size,
		Position = props.Position,
		BackgroundColor3 = Theme.Background,
		Parent = parent,
	}, { Components.corner(6) })
	local fill = Components.create("Frame", {
		Size = UDim2.fromScale(0, 1),
		BackgroundColor3 = props.Color or Theme.Green,
		Parent = bar,
	}, { Components.corner(6) })
	return bar,
		function(alpha: number)
			fill.Size = UDim2.fromScale(math.clamp(alpha, 0, 1), 1)
		end
end

return Components
