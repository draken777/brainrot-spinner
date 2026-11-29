--!strict
-- Extra detail for the market stalls (MarketBuilder builds the frame): a scalloped canopy edge,
-- round posts with caps, a two-tone counter with a glowing trim, hanging lanterns, a back shelf,
-- and goods on the counter that match the stall (potion bottles, big dice, pet beds).
local StallDecor = {}

export type Stall = {
	panel: string, -- "Potions", "DiceShop" or "Pets"
	colors: { Color3 },
	base: CFrame, -- stall center on the ground; +Z faces the bases
	canopy: CFrame, -- center of the sloped canopy
	width: number,
	depth: number,
	postHeight: number,
}

local WOOD = Color3.fromRGB(150, 100, 60)
local WOOD_LIGHT = Color3.fromRGB(205, 160, 105)
local CAP = Color3.fromRGB(255, 215, 90)

local function part(parent: Instance, props: { [string]: any }): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Material = Enum.Material.SmoothPlastic
	for key, value in props do
		(p :: any)[key] = value
	end
	p.Parent = parent
	return p
end

local function ball(
	parent: Instance,
	cframe: CFrame,
	size: number,
	color: Color3,
	material: Enum.Material?
): Part
	return part(parent, {
		Name = "Ball",
		Shape = Enum.PartType.Ball,
		Size = Vector3.one * size,
		CFrame = cframe,
		Color = color,
		Material = material or Enum.Material.SmoothPlastic,
	})
end

-- Upright cylinder centered at `cframe`.
local function cylinder(
	parent: Instance,
	cframe: CFrame,
	height: number,
	diameter: number,
	color: Color3,
	material: Enum.Material?
): Part
	return part(parent, {
		Name = "Cylinder",
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(height, diameter, diameter),
		CFrame = cframe * CFrame.Angles(0, 0, math.rad(90)),
		Color = color,
		Material = material or Enum.Material.SmoothPlastic,
	})
end

local function scallops(model: Model, s: Stall)
	-- Half-balls hanging along the front and side edges of the canopy, in the stripe colors.
	local halfW, halfD = (s.width + 1) / 2, (s.depth + 2) / 2
	local count = 8
	for i = 0, count - 1 do
		local x = -halfW + (i + 0.5) * (2 * halfW / count)
		ball(
			model,
			s.canopy * CFrame.new(x, -0.3, halfD),
			2 * halfW / count,
			s.colors[i % #s.colors + 1]
		)
	end
	for side = -1, 1, 2 do
		for i = 0, 4 do
			local z = -halfD + (i + 0.5) * (2 * halfD / 5)
			ball(
				model,
				s.canopy * CFrame.new(side * halfW, -0.3, z),
				1.6,
				s.colors[i % #s.colors + 1]
			)
		end
	end
end

local function posts(model: Model, s: Stall)
	local halfW, halfD = s.width / 2 - 0.5, s.depth / 2 - 0.5
	for _, corner in
		{ Vector2.new(-1, -1), Vector2.new(1, -1), Vector2.new(-1, 1), Vector2.new(1, 1) }
	do
		local at = s.base * CFrame.new(corner.X * halfW, 0, corner.Y * halfD)
		-- Round post over the square one, with stripes like a candy cane and a golden cap.
		cylinder(
			model,
			at * CFrame.new(0, s.postHeight / 2, 0),
			s.postHeight,
			1.3,
			Color3.new(1, 1, 1)
		)
		for y = 1.5, s.postHeight - 1, 2 do
			cylinder(model, at * CFrame.new(0, y, 0), 0.6, 1.4, s.colors[1])
		end
		cylinder(model, at * CFrame.new(0, 0.3, 0), 0.6, 1.9, WOOD)
		ball(model, at * CFrame.new(0, s.postHeight + 0.2, 0), 1.5, CAP, Enum.Material.Metal)
	end
end

local function counter(model: Model, s: Stall)
	local z = s.depth / 2 - 1
	part(model, {
		Name = "CounterTop",
		Size = Vector3.new(s.width - 1, 0.5, 2.4),
		CFrame = s.base * CFrame.new(0, 3.2, z),
		Color = WOOD_LIGHT,
		Material = Enum.Material.Wood,
	})
	part(model, {
		Name = "CounterFront",
		Size = Vector3.new(s.width - 2, 2.2, 0.3),
		CFrame = s.base * CFrame.new(0, 1.6, z + 0.85),
		Color = s.colors[1],
	})
	part(model, {
		Name = "Trim",
		Size = Vector3.new(s.width - 2, 0.25, 0.35),
		CFrame = s.base * CFrame.new(0, 2.8, z + 0.88),
		Color = s.colors[#s.colors],
		Material = Enum.Material.Neon,
	})
	-- Back wall with two shelves.
	local back = -s.depth / 2 + 1
	part(model, {
		Name = "BackWall",
		Size = Vector3.new(s.width - 2, 6, 0.4),
		CFrame = s.base * CFrame.new(0, 3, back - 0.4),
		Color = WOOD,
	})
	for _, y in { 2.5, 4.7 } do
		part(model, {
			Name = "Shelf",
			Size = Vector3.new(s.width - 3, 0.3, 1.2),
			CFrame = s.base * CFrame.new(0, y, back + 0.3),
			Color = WOOD_LIGHT,
			Material = Enum.Material.Wood,
		})
	end
end

local function lanterns(model: Model, s: Stall)
	local halfW, z = s.width / 2 - 0.5, s.depth / 2 + 0.3
	for side = -1, 1, 2 do
		local top = s.base * CFrame.new(side * halfW, s.postHeight - 1, z)
		part(model, {
			Name = "Chain",
			Size = Vector3.new(0.1, 1, 0.1),
			CFrame = top * CFrame.new(0, -0.5, 0),
			Color = Color3.fromRGB(60, 60, 70),
		})
		local glow = ball(
			model,
			top * CFrame.new(0, -1.4, 0),
			1.1,
			s.colors[1]:Lerp(Color3.new(1, 1, 1), 0.4),
			Enum.Material.Neon
		)
		local light = Instance.new("PointLight")
		light.Color = glow.Color
		light.Range = 12
		light.Brightness = 1.2
		light.Parent = glow
	end
end

-- Goods on the counter and shelves.
local function goods(model: Model, s: Stall)
	local z = s.depth / 2 - 1
	local back = -s.depth / 2 + 1.3
	if s.panel == "Potions" then
		local function bottle(at: CFrame, color: Color3, size: number)
			ball(model, at * CFrame.new(0, size * 0.45, 0), size, color, Enum.Material.Glass)
			cylinder(
				model,
				at * CFrame.new(0, size * 1.05, 0),
				size * 0.45,
				size * 0.35,
				Color3.fromRGB(225, 240, 255),
				Enum.Material.Glass
			)
			cylinder(model, at * CFrame.new(0, size * 1.35, 0), size * 0.2, size * 0.4, WOOD)
		end
		for i, color in s.colors do
			bottle(s.base * CFrame.new(-4.5 + (i - 1) * 2.25, 3.45, z), color, 1.1)
			bottle(s.base * CFrame.new(-4 + (i - 1) * 2, 2.65, back), color, 0.8)
			bottle(
				s.base * CFrame.new(-4 + (i - 1) * 2, 4.85, back),
				s.colors[(i % #s.colors) + 1],
				0.8
			)
		end
	elseif s.panel == "DiceShop" then
		local function die(at: CFrame, size: number, color: Color3)
			part(model, {
				Name = "Die",
				Size = Vector3.one * size,
				CFrame = at * CFrame.new(0, size / 2, 0),
				Color = color,
			})
			for _, face in { Vector3.new(0, 0, 1), Vector3.new(0, 1, 0), Vector3.new(1, 0, 0) } do
				local dot = cylinder(
					model,
					at * CFrame.new(0, size / 2, 0) * CFrame.new(face * (size / 2)),
					0.06,
					size * 0.22,
					Color3.fromRGB(30, 30, 40)
				)
				dot.CFrame = CFrame.lookAt(dot.Position, dot.Position + (at.Rotation * face))
					* CFrame.Angles(0, math.rad(90), 0)
			end
		end
		die(
			s.base * CFrame.new(-3.5, 3.45, z) * CFrame.Angles(0, math.rad(20), 0),
			1.6,
			Color3.new(1, 1, 1)
		)
		die(
			s.base * CFrame.new(3.5, 3.45, z) * CFrame.Angles(0, math.rad(-15), 0),
			1.6,
			Color3.fromRGB(255, 90, 90)
		)
		die(
			s.base
				* CFrame.new(0, s.postHeight + 1.2, s.depth / 2)
				* CFrame.Angles(math.rad(15), math.rad(30), 0),
			2.6,
			Color3.new(1, 1, 1)
		)
		for i = 0, 4 do
			die(
				s.base * CFrame.new(-4 + i * 2, 2.65, back),
				1,
				s.colors[i % #s.colors + 1]:Lerp(Color3.new(1, 1, 1), 0.3)
			)
		end
	elseif s.panel == "Pets" then
		for i, x in { -3.5, 3.5 } do
			local at = s.base * CFrame.new(x, 3.45, z)
			cylinder(
				model,
				at * CFrame.new(0, 0.25, 0),
				0.5,
				2.4,
				s.colors[i % #s.colors + 1],
				Enum.Material.Fabric
			)
			cylinder(
				model,
				at * CFrame.new(0, 0.35, 0),
				0.4,
				1.8,
				Color3.fromRGB(255, 245, 235),
				Enum.Material.Fabric
			)
		end
		-- A big paw print sign over the canopy: a pad and four toes.
		local sign = s.base
			* CFrame.new(0, s.postHeight + 2.2, s.depth / 2)
			* CFrame.Angles(math.rad(90), 0, 0)
		cylinder(model, sign, 0.3, 2.2, s.colors[1])
		for _, offset in
			{
				Vector3.new(-1.1, 0, -1.1),
				Vector3.new(-0.4, 0, -1.6),
				Vector3.new(0.4, 0, -1.6),
				Vector3.new(1.1, 0, -1.1),
			}
		do
			ball(model, sign * CFrame.new(offset), 0.9, s.colors[1])
		end
	end
end

function StallDecor.decorate(model: Model, stall: Stall)
	posts(model, stall)
	scallops(model, stall)
	counter(model, stall)
	lanterns(model, stall)
	goods(model, stall)
end

return StallDecor
