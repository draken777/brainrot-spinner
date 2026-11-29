--!strict
-- Builds the two speed escalators in the corridor between the bases. Each is an anchored strip
-- with a sideways velocity, which carries anyone standing on it like a conveyor.
local Layout = require(script.Parent.Layout)

local ARROW_SPACING = 12
local LANE_COLORS = { [-1] = Color3.fromRGB(60, 220, 120), [1] = Color3.fromRGB(80, 160, 255) }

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

-- A ">" made of two neon bars, pointing along +X or -X.
local function arrow(parent: Instance, position: Vector3, direction: number, color: Color3)
	for _, side in { -1, 1 } do
		local bar = part(parent, {
			Name = "Arrow",
			Size = Vector3.new(0.4, 0.1, 3),
			Color = color,
			Material = Enum.Material.Neon,
			CanCollide = false,
			CanQuery = false,
			CanTouch = false,
		})
		-- Both bars meet at the tip, which points the way the lane moves.
		bar.CFrame = CFrame.new(position + Vector3.new(-direction * 0.5, 0, side * 1))
			* CFrame.Angles(0, -math.rad(45) * side * direction, 0)
	end
end

local function endSign(parent: Instance, position: Vector3, text: string, color: Color3)
	local post = part(parent, {
		Name = "SignPost",
		Size = Vector3.new(0.6, 6, 0.6),
		CFrame = CFrame.new(position + Vector3.new(0, 3, 0)),
		Color = color,
	})
	local gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromScale(8, 2)
	gui.StudsOffsetWorldSpace = Vector3.new(0, 4.5, 0)
	gui.MaxDistance = 150
	gui.Parent = post
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.TextColor3 = color
	label.TextStrokeTransparency = 0.2
	label.Text = text
	label.Parent = gui
end

local function build(parent: Instance)
	local old = parent:FindFirstChild("Escalators")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "Escalators"

	local length = Layout.EscalatorEndX - Layout.EscalatorStartX
	local centerX = (Layout.EscalatorStartX + Layout.EscalatorEndX) / 2
	for _, lane in Layout.EscalatorLanes do
		local color = LANE_COLORS[lane.direction]
		local belt = part(folder, {
			Name = lane.label,
			Size = Vector3.new(length, 0.6, Layout.EscalatorWidth),
			CFrame = CFrame.new(centerX, 0.3, lane.z),
			Color = Color3.fromRGB(45, 45, 55),
			Material = Enum.Material.DiamondPlate,
		})
		belt.AssemblyLinearVelocity = Vector3.new(lane.direction * Layout.EscalatorSpeed, 0, 0)

		-- Flat glowing edges, low enough to walk straight onto the belt from either side.
		for _, side in { -1, 1 } do
			part(folder, {
				Name = "Edge",
				Size = Vector3.new(length, 0.1, 0.5),
				CFrame = CFrame.new(
					centerX,
					0.65,
					lane.z + side * (Layout.EscalatorWidth / 2 - 0.25)
				),
				Color = color,
				Material = Enum.Material.Neon,
				CanCollide = false,
				CanQuery = false,
				CanTouch = false,
			})
		end

		for x = Layout.EscalatorStartX + ARROW_SPACING / 2, Layout.EscalatorEndX, ARROW_SPACING do
			arrow(folder, Vector3.new(x, 0.65, lane.z), lane.direction, color)
		end

		-- Each lane's sign stands where you get on it.
		local startX = if lane.direction < 0 then Layout.EscalatorEndX else Layout.EscalatorStartX
		endSign(
			folder,
			Vector3.new(startX, 0, lane.z + lane.direction * -(Layout.EscalatorWidth / 2 + 1.5)),
			lane.label,
			color
		)
	end

	folder.Parent = parent
end

return { build = build }
