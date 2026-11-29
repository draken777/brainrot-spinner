--!strict
-- Builds the market area at the shop end of the escalators: one 3D building per shop (ShopModels),
-- or, if a building's model is missing, an open stall with a striped canopy (StallDecor adds the
-- details). Each shop's prompt tells the client which menu to open.
local Layout = require(script.Parent.Layout)
local ShopModels = require(script.Parent.ShopModels)
local StallDecor = require(script.Parent.StallDecor)

export type Market = {
	model: Model,
	arrival: CFrame, -- where the Shop button drops players, facing the Dice Shop
}

type StallDef = { name: string, panel: string, model: string, x: number, colors: { Color3 } }

local ORIGIN = Layout.MarketOrigin
local STALL_WIDTH, STALL_DEPTH, POST_HEIGHT = 14, 10, 9
local POST_COLOR = Color3.fromRGB(40, 50, 90)
-- With a 3D building: where its counter stands (in front of the frame's center) and the pad.
local BUILDING_COUNTER_Z, BUILDING_PAD_Z = 4.4, 11

-- In market space, +Z faces the bases; seen from there, -X is on the left.
local STALLS: { StallDef } = {
	{
		name = "POTIONS",
		panel = "Potions",
		model = "potion_shop",
		x = -24,
		colors = {
			Color3.fromRGB(255, 70, 70),
			Color3.fromRGB(255, 200, 60),
			Color3.fromRGB(70, 200, 90),
			Color3.fromRGB(70, 150, 255),
			Color3.fromRGB(170, 90, 255),
		},
	},
	{
		name = "DICE SHOP",
		panel = "DiceShop",
		model = "dice_shop",
		x = 0,
		colors = { Color3.fromRGB(40, 60, 130), Color3.fromRGB(235, 240, 255) },
	},
	{
		name = "PETS",
		panel = "Pets",
		model = "pet_shop",
		x = 24,
		colors = { Color3.fromRGB(230, 80, 110), Color3.fromRGB(150, 160, 210) },
	},
}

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

local function floatingLabel(parent: BasePart, text: string)
	local gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromScale(14, 3)
	gui.StudsOffsetWorldSpace = Vector3.new(0, 4, 0)
	gui.MaxDistance = 200
	gui.Parent = parent
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextStrokeTransparency = 0
	label.Text = text
	label.Parent = gui
end

local function addPad(model: Model, at: CFrame, color: Color3)
	-- Glowing pad in front of the counter where players stand.
	part(model, {
		Name = "Pad",
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(0.2, 8, 8),
		CFrame = at * CFrame.Angles(0, 0, math.rad(90)),
		Color = color,
		Material = Enum.Material.Neon,
		Transparency = 0.5,
		CanCollide = false,
	})
end

local function addPrompt(counter: BasePart, stall: StallDef)
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = "Open"
	prompt.ObjectText = stall.name
	prompt.HoldDuration = 0
	prompt.MaxActivationDistance = 12
	prompt.RequiresLineOfSight = false
	prompt:SetAttribute("OpenPanel", stall.panel)
	prompt.Parent = counter
end

-- The 3D building: the model is solid on its own, so the counter here only carries the prompt.
local function buildBuilding(model: Model, stall: StallDef, base: CFrame): boolean
	local building = ShopModels.place(stall.model, model, base)
	if not building then
		return false
	end
	local counter = part(model, {
		Name = "Counter",
		Size = Vector3.new(10, 3, 2),
		CFrame = base * CFrame.new(0, 1.9, BUILDING_COUNTER_Z),
		Transparency = 1,
		CanCollide = false,
	})
	local top = ShopModels.height(building, base)
	floatingLabel(
		part(model, {
			Name = "LabelAnchor",
			Size = Vector3.one,
			CFrame = base * CFrame.new(0, top + 1, 0),
			Transparency = 1,
			CanCollide = false,
		}),
		stall.name
	)
	addPad(model, base * CFrame.new(0, 0.1, BUILDING_PAD_Z), stall.colors[1])
	addPrompt(counter, stall)
	return true
end

local function buildStall(model: Model, stall: StallDef)
	local base = ORIGIN * CFrame.new(stall.x, 0, 0)
	if buildBuilding(model, stall, base) then
		return
	end
	local halfW, halfD = STALL_WIDTH / 2 - 0.5, STALL_DEPTH / 2 - 0.5
	for _, corner in
		{
			Vector3.new(-1, 0, -1),
			Vector3.new(1, 0, -1),
			Vector3.new(-1, 0, 1),
			Vector3.new(1, 0, 1),
		}
	do
		part(model, {
			Name = "Post",
			Size = Vector3.new(1, POST_HEIGHT, 1),
			CFrame = base * CFrame.new(corner.X * halfW, POST_HEIGHT / 2, corner.Z * halfD),
			Color = POST_COLOR,
		})
	end

	local counter = part(model, {
		Name = "Counter",
		Size = Vector3.new(STALL_WIDTH - 2, 3, 1.5),
		CFrame = base * CFrame.new(0, 1.5, halfD - 1),
		Color = POST_COLOR,
		Material = Enum.Material.WoodPlanks,
	})

	-- Striped canopy, sloping down toward the front.
	local stripes = 7
	local stripeWidth = (STALL_WIDTH + 1) / stripes
	local canopy = base * CFrame.new(0, POST_HEIGHT + 0.6, 0) * CFrame.Angles(math.rad(-12), 0, 0)
	for i = 1, stripes do
		local x = (i - (stripes + 1) / 2) * stripeWidth
		part(model, {
			Name = "Canopy",
			Size = Vector3.new(stripeWidth, 0.6, STALL_DEPTH + 2),
			CFrame = canopy * CFrame.new(x, 0, 0),
			Color = stall.colors[(i - 1) % #stall.colors + 1],
		})
	end
	StallDecor.decorate(model, {
		panel = stall.panel,
		colors = stall.colors,
		base = base,
		canopy = canopy,
		width = STALL_WIDTH,
		depth = STALL_DEPTH,
		postHeight = POST_HEIGHT,
	})
	floatingLabel(
		part(model, {
			Name = "LabelAnchor",
			Size = Vector3.one,
			CFrame = base * CFrame.new(0, POST_HEIGHT + 2, 0),
			Transparency = 1,
			CanCollide = false,
		}),
		stall.name
	)

	addPad(model, base * CFrame.new(0, 0.1, halfD + 5), stall.colors[1])
	addPrompt(counter, stall)
end

local function build(parent: Instance): Market
	local old = parent:FindFirstChild("Market")
	if old then
		old:Destroy()
	end
	local model = Instance.new("Model")
	model.Name = "Market"

	part(model, {
		Name = "Plaza",
		Size = Vector3.new(80, 0.4, 36),
		CFrame = ORIGIN * CFrame.new(0, 0.2, 6),
		Color = Color3.fromRGB(110, 190, 110),
		Material = Enum.Material.Grass,
	})
	for _, stall in STALLS do
		buildStall(model, stall)
	end

	model.Parent = parent
	return {
		model = model,
		-- On the Dice Shop pad, looking at its counter.
		arrival = ORIGIN * CFrame.new(0, 4, STALL_DEPTH / 2 + 7),
	}
end

return { build = build }
