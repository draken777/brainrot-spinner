--!strict
-- Dresses the map: grass ground, stone walkways, trees, rocks and street lamps. Kept to a few
-- hundred simple parts so it stays light on phones.
local Layout = require(script.Parent.Layout)

local GRASS = Color3.fromRGB(95, 170, 80)
local GRASS_OUTSIDE = Color3.fromRGB(70, 135, 60)
local PATH = Color3.fromRGB(190, 175, 150)
local TRUNK = Color3.fromRGB(110, 75, 45)
local LEAVES =
	{ Color3.fromRGB(70, 160, 70), Color3.fromRGB(95, 185, 75), Color3.fromRGB(60, 140, 90) }
local ROCK = Color3.fromRGB(130, 130, 140)
local LAMP_POST = Color3.fromRGB(40, 45, 60)
local LAMP_LIGHT = Color3.fromRGB(255, 220, 150)

local LAMP_SPACING = 45
local TREE_SPACING = 30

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

local function ground(parent: Instance)
	local x0, x1, z0, z1 = Layout.MapMinX, Layout.MapMaxX, Layout.MapMinZ, Layout.MapMaxZ
	-- Its top sits just above the place's Baseplate so the two never flicker.
	part(parent, {
		Name = "Grass",
		Size = Vector3.new(x1 - x0, 1, z1 - z0),
		CFrame = CFrame.new((x0 + x1) / 2, -0.45, (z0 + z1) / 2),
		Color = GRASS,
		Material = Enum.Material.Plastic,
		TopSurface = Enum.SurfaceType.Studs, -- the classic blocky Roblox look
	})
	-- Walkways between the escalators and the bases, from the market to the far end.
	local startX, endX = Layout.EscalatorStartX - 20, Layout.EscalatorEndX + 10
	for _, side in { -1, 1 } do
		part(parent, {
			Name = "Path",
			Size = Vector3.new(endX - startX, 1, 20),
			CFrame = CFrame.new((startX + endX) / 2, -0.4, side * 19),
			Color = PATH,
			Material = Enum.Material.Plastic,
			TopSurface = Enum.SurfaceType.Studs,
		})
	end

	local baseplate = workspace:FindFirstChild("Baseplate")
	if baseplate and baseplate:IsA("BasePart") then
		baseplate.Color = GRASS_OUTSIDE
		baseplate.Material = Enum.Material.Plastic
		baseplate.TopSurface = Enum.SurfaceType.Studs
	end
end

local function tree(parent: Instance, at: Vector3, random: Random)
	local height = random:NextNumber(7, 11)
	part(parent, {
		Name = "Trunk",
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(height, 1.6, 1.6),
		CFrame = CFrame.new(at + Vector3.new(0, height / 2, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = TRUNK,
		Material = Enum.Material.Wood,
	})
	local leaves = LEAVES[random:NextInteger(1, #LEAVES)]
	local size = random:NextNumber(7, 10)
	part(parent, {
		Name = "Leaves",
		Shape = Enum.PartType.Ball,
		Size = Vector3.one * size,
		CFrame = CFrame.new(at + Vector3.new(0, height + size * 0.25, 0)),
		Color = leaves,
		Material = Enum.Material.Grass,
		CanCollide = false,
	})
	part(parent, {
		Name = "Leaves",
		Shape = Enum.PartType.Ball,
		Size = Vector3.one * size * 0.7,
		CFrame = CFrame.new(at + Vector3.new(size * 0.3, height + size * 0.55, 0)),
		Color = leaves,
		Material = Enum.Material.Grass,
		CanCollide = false,
	})
end

local function rock(parent: Instance, at: Vector3, random: Random)
	local size =
		Vector3.new(random:NextNumber(3, 6), random:NextNumber(2, 4), random:NextNumber(3, 6))
	local turn = CFrame.Angles(0, random:NextNumber(0, math.pi), math.rad(8))
	part(parent, {
		Name = "Rock",
		Size = size,
		CFrame = CFrame.new(at + Vector3.new(0, size.Y / 2 - 0.5, 0)) * turn,
		Color = ROCK,
		Material = Enum.Material.Slate,
	})
end

local function lamp(parent: Instance, at: Vector3)
	part(parent, {
		Name = "LampPost",
		Size = Vector3.new(0.6, 10, 0.6),
		CFrame = CFrame.new(at + Vector3.new(0, 5, 0)),
		Color = LAMP_POST,
		Material = Enum.Material.Metal,
	})
	local bulb = part(parent, {
		Name = "Lamp",
		Shape = Enum.PartType.Ball,
		Size = Vector3.one * 1.6,
		CFrame = CFrame.new(at + Vector3.new(0, 10.4, 0)),
		Color = LAMP_LIGHT,
		Material = Enum.Material.Neon,
		CanCollide = false,
	})
	local light = Instance.new("PointLight")
	light.Color = LAMP_LIGHT
	light.Range = 18
	light.Brightness = 1.2
	light.Shadows = false
	light.Parent = bulb
end

local function decorate(parent: Instance)
	local random = Random.new(7) -- fixed seed: the same layout on every server
	local x0, x1 = Layout.MapMinX + 8, Layout.MapMaxX - 8
	local backZ = Layout.MapMaxZ - 12

	-- A row of trees along the back fence on both sides.
	for x = x0, x1, TREE_SPACING do
		for _, side in { -1, 1 } do
			tree(
				parent,
				Vector3.new(
					x + random:NextNumber(-5, 5),
					0,
					side * (backZ - random:NextNumber(0, 6))
				),
				random
			)
		end
	end
	-- Trees and rocks in the gaps between neighboring bases.
	local half = (Layout.PlotsPerRow - 1) / 2
	for i = 1, Layout.PlotsPerRow - 1 do
		local x = (i - 1 - half + 0.5) * Layout.PlotSpacingX
		for _, side in { -1, 1 } do
			tree(parent, Vector3.new(x, 0, side * (Layout.PlotRowZ + 10)), random)
			rock(parent, Vector3.new(x + 4, 0, side * (Layout.PlotRowZ - 12)), random)
		end
	end
	-- Trees and rocks framing the market, behind and beside the stalls.
	local marketX = Layout.MarketOrigin.Position.X
	for _, offset in
		{
			Vector3.new(-35, 0, -55),
			Vector3.new(-35, 0, 75),
			Vector3.new(-40, 0, 10),
			Vector3.new(25, 0, -60),
			Vector3.new(25, 0, 80),
		}
	do
		tree(parent, Vector3.new(marketX + offset.X, 0, offset.Z), random)
	end
	for _, z in { -80, -45, 70, 95 } do
		rock(parent, Vector3.new(marketX + random:NextNumber(-30, 20), 0, z), random)
	end

	-- Street lamps along the outer edge of both walkways.
	for x = Layout.EscalatorStartX, Layout.EscalatorEndX, LAMP_SPACING do
		for _, side in { -1, 1 } do
			lamp(parent, Vector3.new(x, 0, side * 28.5))
		end
	end
end

local function build(parent: Instance)
	local old = parent:FindFirstChild("Environment")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "Environment"
	ground(folder)
	decorate(folder)
	folder.Parent = parent
end

return { build = build }
