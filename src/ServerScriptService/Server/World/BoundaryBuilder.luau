--!strict
-- Fences in the playable area (Layout.Map*): a low wooden fence players can see, with a tall
-- invisible wall on the same line so nobody can jump or walk off the map.
local Layout = require(script.Parent.Layout)

local FENCE_HEIGHT = 5
local WALL_HEIGHT = 150
local POST_SPACING = 16
local WOOD = Color3.fromRGB(120, 80, 50)
local WOOD_LIGHT = Color3.fromRGB(160, 115, 70)

local function part(parent: Instance, props: { [string]: any }): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Material = Enum.Material.Wood
	for key, value in props do
		(p :: any)[key] = value
	end
	p.Parent = parent
	return p
end

-- One straight side from a to b (both on the ground).
local function side(parent: Instance, a: Vector3, b: Vector3)
	local length = (b - a).Magnitude
	local center = (a + b) / 2
	local facing = CFrame.lookAt(center, b) -- the side runs along its local -Z

	for _, height in { 1.6, 3.6 } do
		part(parent, {
			Name = "Rail",
			Size = Vector3.new(0.5, 0.6, length),
			CFrame = facing + Vector3.new(0, height, 0),
			Color = WOOD_LIGHT,
		})
	end
	local posts = math.max(1, math.floor(length / POST_SPACING))
	for i = 0, posts do
		local at = a:Lerp(b, i / posts)
		part(parent, {
			Name = "Post",
			Size = Vector3.new(1, FENCE_HEIGHT, 1),
			CFrame = CFrame.new(at + Vector3.new(0, FENCE_HEIGHT / 2, 0)),
			Color = WOOD,
		})
	end

	part(parent, {
		Name = "InvisibleWall",
		Size = Vector3.new(2, WALL_HEIGHT, length + 2),
		CFrame = facing + Vector3.new(0, WALL_HEIGHT / 2, 0),
		Transparency = 1,
		CanQuery = false,
		CastShadow = false,
	})
end

local function build(parent: Instance)
	local old = parent:FindFirstChild("Boundary")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "Boundary"

	local x0, x1, z0, z1 = Layout.MapMinX, Layout.MapMaxX, Layout.MapMinZ, Layout.MapMaxZ
	local corners = {
		Vector3.new(x0, 0, z0),
		Vector3.new(x1, 0, z0),
		Vector3.new(x1, 0, z1),
		Vector3.new(x0, 0, z1),
	}
	for i, corner in corners do
		side(folder, corner, corners[i % #corners + 1])
	end
	folder.Parent = parent
end

return { build = build }
