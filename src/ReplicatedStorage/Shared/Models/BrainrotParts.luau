--!strict
-- Small building blocks for brainrot models: a shaped part helper and the optional props
-- (cups, bats, hats, rings...) a Look can ask for.
local BrainrotParts = {}

-- Where the main pieces ended up, so props can attach to them. All in model space.
export type Frame = {
	body: CFrame,
	bodySize: Vector3,
	face: CFrame,
	faceSize: Vector3,
}

function BrainrotParts.part(parent: Instance, props: { [string]: any }): BasePart
	local p = Instance.new(props.ClassName or "Part") :: BasePart
	p.Anchored = true
	p.CanCollide = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Material = Enum.Material.SmoothPlastic
	for key, value in props do
		if key ~= "ClassName" then
			(p :: any)[key] = value
		end
	end
	p.Parent = parent
	return p
end

-- A Ball, Block or upright Cylinder. Cylinder sizes are (diameter, height, diameter).
function BrainrotParts.shaped(
	parent: Instance,
	shape: string,
	size: Vector3,
	cframe: CFrame,
	color: Color3,
	material: Enum.Material?
): BasePart
	local props: { [string]: any } =
		{ Color = color, Material = material or Enum.Material.SmoothPlastic }
	if shape == "Cylinder" then
		props.Shape = Enum.PartType.Cylinder
		props.Size = Vector3.new(size.Y, size.X, size.Z)
		props.CFrame = cframe * CFrame.Angles(0, 0, math.rad(90))
	elseif shape == "Ball" then
		-- A sphere mesh stretches to the part's size, so balls can be egg- or shark-shaped.
		props.Size = size
		props.CFrame = cframe
		local ball = BrainrotParts.part(parent, props)
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType = Enum.MeshType.Sphere
		mesh.Parent = ball
		return ball
	else
		props.Size = size
		props.CFrame = cframe
	end
	return BrainrotParts.part(parent, props)
end

local part, shaped = BrainrotParts.part, BrainrotParts.shaped

local function faceTop(f: Frame, up: number): CFrame
	return f.face * CFrame.new(0, f.faceSize.Y / 2 + up, 0)
end

type Builder = (model: Model, f: Frame, color: Color3) -> ()

local DEFAULT_COLORS: { [string]: Color3 } = {
	cup = Color3.fromRGB(250, 250, 250),
	coffee = Color3.fromRGB(110, 70, 40),
	bat = Color3.fromRGB(140, 90, 50),
	gun = Color3.fromRGB(30, 30, 30),
	leaves = Color3.fromRGB(60, 160, 60),
	ring = Color3.fromRGB(220, 200, 150),
	propeller = Color3.fromRGB(60, 60, 70),
	toilet = Color3.fromRGB(250, 250, 250),
	hat = Color3.fromRGB(30, 30, 30),
	glasses = Color3.fromRGB(20, 20, 20),
	tutu = Color3.fromRGB(255, 170, 210),
	spikes = Color3.fromRGB(250, 240, 200),
	horns = Color3.fromRGB(150, 110, 70),
	horn = Color3.fromRGB(240, 235, 220),
	helmet = Color3.fromRGB(200, 170, 60),
	antenna = Color3.fromRGB(150, 150, 160),
}

local builders: { [string]: Builder } = {
	cup = function(model, f, color)
		local d, h = f.faceSize.X * 0.6, f.faceSize.Y * 0.5
		shaped(model, "Cylinder", Vector3.new(d, h, d), faceTop(f, h / 2 - 0.1), color)
		shaped(
			model,
			"Cylinder",
			Vector3.new(d * 0.85, 0.1, d * 0.85),
			faceTop(f, h - 0.05),
			DEFAULT_COLORS.coffee
		)
	end,
	coffee = function(model, f, color)
		local s = f.bodySize
		shaped(
			model,
			"Cylinder",
			Vector3.new(s.X * 0.85, 0.15, s.Z * 0.85),
			f.body * CFrame.new(0, s.Y / 2, 0),
			color
		)
	end,
	bat = function(model, f, color)
		local s = f.bodySize
		local at = f.body * CFrame.new(s.X / 2 + 0.4, 0, 0) * CFrame.Angles(0, 0, math.rad(-25))
		shaped(model, "Cylinder", Vector3.new(0.5, s.Y * 1.3, 0.5), at, color, Enum.Material.Wood)
	end,
	gun = function(model, f, color)
		local s = f.bodySize
		part(model, {
			Size = Vector3.new(0.4, 0.5, 1.6),
			CFrame = f.body * CFrame.new(s.X / 2 + 0.35, -s.Y * 0.1, -0.4),
			Color = color,
		})
	end,
	leaves = function(model, f, color)
		for i = 0, 3 do
			local at = faceTop(f, 0.3)
				* CFrame.Angles(0, i * math.pi / 2, math.rad(25))
				* CFrame.new(0, 0.5, 0)
			part(model, { Size = Vector3.new(0.3, 1.2, 0.6), CFrame = at, Color = color })
		end
	end,
	ring = function(model, f, color)
		local d = f.bodySize.X * 1.8
		local at = f.body * CFrame.Angles(math.rad(15), 0, 0)
		shaped(model, "Cylinder", Vector3.new(d, 0.2, d), at, color)
	end,
	propeller = function(model, f, color)
		local s = f.bodySize
		local hub = f.body * CFrame.new(0, 0, -s.Z / 2 - 0.25)
		part(
			model,
			{ Shape = Enum.PartType.Ball, Size = Vector3.one * 0.6, CFrame = hub, Color = color }
		)
		part(model, {
			Size = Vector3.new(s.X * 1.1, 0.3, 0.15),
			CFrame = hub * CFrame.new(0, 0, -0.2),
			Color = color,
		})
	end,
	toilet = function(model, f, color)
		local s = f.bodySize
		local h = s.Y * 0.35
		shaped(
			model,
			"Cylinder",
			Vector3.new(s.X * 1.8, h, s.X * 1.8),
			f.body * CFrame.new(0, -s.Y / 2 + h / 2, 0),
			color
		)
	end,
	hat = function(model, f, color)
		local w = f.faceSize.X
		shaped(model, "Cylinder", Vector3.new(w * 0.95, 0.15, w * 0.95), faceTop(f, -0.1), color)
		shaped(
			model,
			"Cylinder",
			Vector3.new(w * 0.55, w * 0.5, w * 0.55),
			faceTop(f, w * 0.25 - 0.1),
			color
		)
	end,
	glasses = function(model, f, color)
		local fs = f.faceSize
		local at = f.face * CFrame.new(0, fs.Y * 0.12, -fs.Z * 0.5)
		part(
			model,
			{ Size = Vector3.new(fs.X * 0.75, fs.Y * 0.2, 0.15), CFrame = at, Color = color }
		)
	end,
	tutu = function(model, f, color)
		local s = f.bodySize
		shaped(
			model,
			"Cylinder",
			Vector3.new(s.X * 1.8, 0.35, s.Z * 1.8),
			f.body * CFrame.new(0, -s.Y * 0.3, 0),
			color
		)
	end,
	spikes = function(model, f, color)
		local s = f.bodySize
		for i = 0, 7 do
			local angle = i * math.pi / 4
			local at = f.body
				* CFrame.new(
					math.cos(angle) * s.X / 2,
					((i % 3) - 1) * s.Y * 0.25,
					math.sin(angle) * s.Z / 2
				)
			part(model, {
				Shape = Enum.PartType.Ball,
				Size = Vector3.one * 0.35,
				CFrame = at,
				Color = color,
			})
		end
	end,
	horns = function(model, f, color)
		local fs = f.faceSize
		for _, side in { -1, 1 } do
			local at = f.face * CFrame.new(side * fs.X * 0.45, fs.Y * 0.35, 0)
			part(model, {
				Shape = Enum.PartType.Ball,
				Size = Vector3.one * fs.X * 0.35,
				CFrame = at,
				Color = color,
			})
		end
	end,
	horn = function(model, f, color)
		local fs = f.faceSize
		local at = f.face
			* CFrame.new(0, fs.Y * 0.15, -fs.Z * 0.5 - 0.3)
			* CFrame.Angles(math.rad(40), 0, 0)
		part(model, { Size = Vector3.new(0.4, 0.4, 1), CFrame = at, Color = color })
	end,
	helmet = function(model, f, color)
		local fs = f.faceSize
		shaped(model, "Ball", fs * 1.08, f.face * CFrame.new(0, fs.Y * 0.2, 0.05), color).Transparency =
			0.2
	end,
	antenna = function(model, f, color)
		local s = f.bodySize
		local base = f.body * CFrame.new(s.X * 0.2, s.Y / 2 + 0.6, 0)
		part(model, { Size = Vector3.new(0.15, 1.2, 0.15), CFrame = base, Color = color })
		part(model, {
			Shape = Enum.PartType.Ball,
			Size = Vector3.one * 0.4,
			CFrame = base * CFrame.new(0, 0.7, 0),
			Color = Color3.fromRGB(255, 60, 60),
			Material = Enum.Material.Neon,
		})
	end,
}

-- Adds a named prop. `value` is a custom color, or true to use the prop's default.
function BrainrotParts.addProp(model: Model, name: string, value: Color3 | boolean, f: Frame)
	local builder = builders[name]
	if not builder then
		warn(`[BrainrotParts] Unknown prop {name}`)
		return
	end
	builder(model, f, if typeof(value) == "Color3" then value else DEFAULT_COLORS[name])
end

return BrainrotParts
