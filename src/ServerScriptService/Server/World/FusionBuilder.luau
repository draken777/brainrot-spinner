--!strict
-- Builds the Fusion Machine at the far end of the escalators, facing the market: the 3D model
-- (ShopModels "fusion_machine") or, if it is missing, a part-built glowing tank with three feeder
-- pillars. Either way a console up front carries the prompt that opens the Fusion menu.
local Layout = require(script.Parent.Layout)
local ShopModels = require(script.Parent.ShopModels)

local ORIGIN = Layout.FusionOrigin -- local +Z faces the market
local BODY_COLOR = Color3.fromRGB(45, 30, 80)
local GLOW = Color3.fromRGB(190, 90, 255)
local GLOW_2 = Color3.fromRGB(60, 230, 220)
local UPRIGHT = CFrame.Angles(0, 0, math.rad(90)) -- turns a cylinder's axis from X to Y

local function part(parent: Instance, props: { [string]: any }): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Material = Enum.Material.SmoothPlastic
	for key, value in props do
		(p :: any)[key] = value
	end
	p.Parent = parent
	return p
end

-- An upright cylinder of this height and diameter, its bottom at y.
local function column(
	parent: Instance,
	name: string,
	at: CFrame,
	y: number,
	height: number,
	diameter: number,
	props: { [string]: any }?
): Part
	local p = part(parent, {
		Name = name,
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(height, diameter, diameter),
		CFrame = at * CFrame.new(0, y + height / 2, 0) * UPRIGHT,
		Color = BODY_COLOR,
	})
	for key, value in props or {} do
		(p :: any)[key] = value
	end
	return p
end

local function floatingLabel(parent: BasePart, text: string)
	local gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromScale(20, 3.5)
	gui.MaxDistance = 250
	gui.Parent = parent
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.TextColor3 = Color3.fromRGB(240, 200, 255)
	label.TextStrokeTransparency = 0
	label.Text = text
	label.Parent = gui
end

-- The old look: tank, dome, core, label and feeders. Returns the console.
local function buildParts(model: Model): Part
	-- The tank: a base, a tall body with glowing rings, and a glass dome full of light.
	local center = ORIGIN * CFrame.new(0, 0, -5)
	column(model, "Base", center, 0.4, 2, 16)
	column(model, "Body", center, 2.4, 10, 11, { Material = Enum.Material.Metal })
	for i, y in { 4.5, 8.5 } do
		column(
			model,
			"Ring",
			center,
			y,
			0.8,
			11.6,
			{ Color = if i == 1 then GLOW else GLOW_2, Material = Enum.Material.Neon }
		)
	end
	part(model, {
		Name = "Dome",
		Shape = Enum.PartType.Ball,
		Size = Vector3.new(11, 11, 11),
		CFrame = center * CFrame.new(0, 12.4, 0),
		Color = GLOW,
		Material = Enum.Material.Glass,
		Transparency = 0.35,
	})
	local core = part(model, {
		Name = "Core",
		Shape = Enum.PartType.Ball,
		Size = Vector3.new(5, 5, 5),
		CFrame = center * CFrame.new(0, 13, 0),
		Color = GLOW_2,
		Material = Enum.Material.Neon,
		CanCollide = false,
	})
	local light = Instance.new("PointLight")
	light.Color = GLOW
	light.Range = 24
	light.Brightness = 2
	light.Parent = core
	floatingLabel(
		part(model, {
			Name = "LabelAnchor",
			Size = Vector3.one,
			CFrame = center * CFrame.new(0, 21, 0),
			Transparency = 1,
			CanCollide = false,
		}),
		"FUSION MACHINE"
	)

	-- Three feeder pillars in an arc in front: three go in, one comes out.
	for i = -1, 1 do
		local at = center * CFrame.Angles(0, math.rad(i * 40), 0) * CFrame.new(0, 0, 10)
		column(model, "Feeder", at, 0.4, 4, 2.4, { Material = Enum.Material.Metal })
		column(
			model,
			"FeederGlow",
			at,
			4.4,
			0.6,
			2.8,
			{ Color = GLOW_2, Material = Enum.Material.Neon }
		)
	end

	return part(model, {
		Name = "Console",
		Size = Vector3.new(8, 3, 2),
		CFrame = ORIGIN * CFrame.new(0, 1.9, 9),
		Color = BODY_COLOR,
		Material = Enum.Material.Metal,
	})
end

local function build(parent: Instance)
	local old = parent:FindFirstChild("FusionMachine")
	if old then
		old:Destroy()
	end
	local model = Instance.new("Model")
	model.Name = "FusionMachine"

	part(model, {
		Name = "Plaza",
		Size = Vector3.new(34, 0.4, 34),
		CFrame = ORIGIN * CFrame.new(0, 0.2, 2),
		Color = Color3.fromRGB(70, 55, 120),
		Material = Enum.Material.Slate,
	})

	local console: Part
	local building = ShopModels.place("fusion_machine", model, ORIGIN)
	if building then
		-- The model has its own console and is solid; this one only carries the prompt.
		console = part(model, {
			Name = "Console",
			Size = Vector3.new(8, 3, 2.4),
			CFrame = ORIGIN * CFrame.new(0, 1.9, 9),
			Transparency = 1,
			CanCollide = false,
		})
		local core = building:FindFirstChild("GlowCore")
		if core then
			local light = Instance.new("PointLight")
			light.Color = GLOW_2
			light.Range = 24
			light.Brightness = 2
			light.Parent = core
		end
		local top = ShopModels.height(building, ORIGIN)
		floatingLabel(
			part(model, {
				Name = "LabelAnchor",
				Size = Vector3.one,
				CFrame = ORIGIN * CFrame.new(0, top + 1.5, -5),
				Transparency = 1,
				CanCollide = false,
			}),
			"FUSION MACHINE"
		)
	else
		console = buildParts(model)
	end
	part(model, {
		Name = "Pad",
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(0.2, 8, 8),
		CFrame = ORIGIN * CFrame.new(0, 0.5, 14) * CFrame.Angles(0, 0, math.rad(90)),
		Color = GLOW,
		Material = Enum.Material.Neon,
		Transparency = 0.5,
		CanCollide = false,
	})

	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = "Open"
	prompt.ObjectText = "Fusion Machine"
	prompt.HoldDuration = 0
	prompt.MaxActivationDistance = 12
	prompt.RequiresLineOfSight = false
	prompt:SetAttribute("OpenPanel", "Fusion")
	prompt.Parent = console

	model.Parent = parent
end

return { build = build }
