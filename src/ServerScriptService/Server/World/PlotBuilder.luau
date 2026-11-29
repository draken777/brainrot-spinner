--!strict
-- Builds one empty base: a raised stone platform with a red carpet down the middle and a column of
-- pedestals (slots) on each side, facing the carpet. Each pedestal has a green cash pad on its
-- carpet side. Every Settings.SlotsPerFloor slots make one floor; upper floors stand on towers and
-- an elevator at the back of each floor goes up and down (FloorService). Glass walls close in the
-- sides and back; the first floor's front is open. In plot space, -Z is the front (facing the
-- escalators).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Settings = require(ReplicatedStorage.Shared.Config.Settings)

export type Plot = {
	index: number,
	model: Model,
	spawn: BasePart,
	slots: { BasePart },
	signLabels: { TextLabel },
	cashPads: { BasePart }, -- one in front of each slot; step on it to collect what that brainrot made
	padLabels: { TextLabel }, -- the amount waiting on each pad
	elevators: { BasePart }, -- one per floor, with Up/Down prompts; its Floor attribute says which
	floorSpawns: { CFrame }, -- where the elevator drops players on each floor
	owner: Player?,
}

local SIZE = Vector3.new(64, 2, 64)
local CARPET_WIDTH = 24 -- also the width of the entrance ramp and the arch over it
local RAMP_LENGTH = 6
local STONE = Color3.fromRGB(85, 95, 130)
local CARPET = Color3.fromRGB(225, 45, 75)
-- The classic blocky look: plain plastic with Roblox studs on top.
local STUDS = { Material = Enum.Material.Plastic, TopSurface = Enum.SurfaceType.Studs }

-- Two columns of pedestals, left and right of the carpet, filled from the entrance back and
-- alternating sides, so new slots open on both sides evenly.
local COLUMN_X = 19 -- pedestal centers, either side of the middle
local PAD_X = 14 -- cash pads, between the pedestals and the carpet
local FIRST_ROW = 8 -- studs in from the front edge
local ROW_PITCH = 11 -- leaves 5 studs between neighboring pedestals
local PEDESTAL = Vector3.new(6, 1.2, 6)
local CASH_PAD = Vector3.new(3, 0.3, 5)
local FLOOR_HEIGHT = 16 -- from one floor's surface to the next
local FLOORS = math.ceil(Settings.MaxSlots / Settings.SlotsPerFloor)
local PAD_COLOR = Color3.fromRGB(70, 220, 110)
local WALL_THICKNESS = 1
local PARAPET = 6 -- the walls rise this far above the top floor
local GLASS = Color3.fromRGB(190, 225, 255)
local GLASS_TRANSPARENCY = 0.6
local TOWER = 3 -- corner tower width
local TOWER_COLOR = Color3.fromRGB(45, 45, 60)
local TOWER_LIGHT = Color3.fromRGB(255, 40, 60)
local CEILING_LIGHT = Color3.fromRGB(255, 244, 220) -- warm white lamps under the upper floors

local function part(props: { [string]: any }, style: { [string]: any }?): BasePart
	local p = Instance.new(props.ClassName or "Part") :: BasePart
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Material = Enum.Material.SmoothPlastic
	for key, value in props do
		if key ~= "ClassName" then
			(p :: any)[key] = value
		end
	end
	for key, value in style or {} do
		(p :: any)[key] = value
	end
	return p
end

local function addSignFace(sign: BasePart, face: Enum.NormalId): TextLabel
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 40
	gui.Parent = sign

	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextStrokeTransparency = 0.3
	label.Text = "Free Plot"
	label.Parent = gui
	return label
end

-- See-through glass walls on the sides and back, up past the top floor, with tall dark towers at
-- the corners. The whole front of the first floor stays open; above it, the top floor's front is
-- glass too.
local function buildWalls(model: Model, origin: CFrame, trim: Color3, top: number)
	local half = SIZE / 2
	local height = (FLOORS - 1) * FLOOR_HEIGHT + PARAPET
	local inset = WALL_THICKNESS / 2
	local function glass(size: Vector3, offset: Vector3)
		part({
			Name = "Wall",
			Size = size,
			CFrame = origin * CFrame.new(offset),
			Color = GLASS,
			Material = Enum.Material.Glass,
			Transparency = GLASS_TRANSPARENCY,
		}).Parent =
			model
	end
	glass(
		Vector3.new(WALL_THICKNESS, height, SIZE.Z),
		Vector3.new(-half.X + inset, top + height / 2, 0)
	)
	glass(
		Vector3.new(WALL_THICKNESS, height, SIZE.Z),
		Vector3.new(half.X - inset, top + height / 2, 0)
	)
	glass(
		Vector3.new(SIZE.X, height, WALL_THICKNESS),
		Vector3.new(0, top + height / 2, half.Z - inset)
	)
	local openHeight = FLOOR_HEIGHT - 1.6 -- the open front, up to the edge of the deck above
	local upper = height - openHeight
	glass(
		Vector3.new(SIZE.X, upper, WALL_THICKNESS),
		Vector3.new(0, top + openHeight + upper / 2, -half.Z + inset)
	)
	-- A trim-colored frame along the top of the glass.
	part({
		Name = "WallCap",
		Size = Vector3.new(SIZE.X + 1, 0.6, WALL_THICKNESS + 1),
		CFrame = origin * CFrame.new(0, top + height, -half.Z + inset),
		Color = trim,
	}).Parent =
		model
	part({
		Name = "WallCap",
		Size = Vector3.new(SIZE.X + 1, 0.6, WALL_THICKNESS + 1),
		CFrame = origin * CFrame.new(0, top + height, half.Z - inset),
		Color = trim,
	}).Parent =
		model
	for _, side in { -1, 1 } do
		part({
			Name = "WallCap",
			Size = Vector3.new(WALL_THICKNESS + 1, 0.6, SIZE.Z + 1),
			CFrame = origin * CFrame.new(side * (half.X - inset), top + height, 0),
			Color = trim,
		}).Parent =
			model
	end
	-- Corner towers with a glowing red top.
	for _, corner in
		{
			Vector3.new(-1, 0, -1),
			Vector3.new(1, 0, -1),
			Vector3.new(-1, 0, 1),
			Vector3.new(1, 0, 1),
		}
	do
		local at = Vector3.new(corner.X * (half.X - 1), 0, corner.Z * (half.Z - 1))
		local towerHeight = height + 3
		part({
			Name = "Tower",
			Size = Vector3.new(TOWER, towerHeight, TOWER),
			CFrame = origin * CFrame.new(at + Vector3.new(0, top + towerHeight / 2, 0)),
			Color = TOWER_COLOR,
		}, STUDS).Parent =
			model
		part({
			Name = "TowerBand",
			Size = Vector3.new(TOWER + 0.4, 0.6, TOWER + 0.4),
			CFrame = origin * CFrame.new(at + Vector3.new(0, top + openHeight, 0)),
			Color = trim,
			Material = Enum.Material.Neon,
		}).Parent =
			model
		part({
			Name = "TowerLight",
			Shape = Enum.PartType.Ball,
			Size = Vector3.one * (TOWER + 0.8),
			CFrame = origin * CFrame.new(at + Vector3.new(0, top + towerHeight + 0.6, 0)),
			Color = TOWER_LIGHT,
			Material = Enum.Material.Neon,
		}).Parent =
			model
	end
end

local function build(index: number, origin: CFrame, trim: Color3, parent: Instance): Plot
	local model = Instance.new("Model")
	model.Name = `Plot{index}`
	local half = SIZE / 2
	local top = SIZE.Y

	-- A lighter skirt in the plot's trim color, then the raised stone platform on top.
	part({
		Name = "Skirt",
		Size = Vector3.new(SIZE.X + 3, 1, SIZE.Z + 3),
		CFrame = origin * CFrame.new(0, 0.5, 0),
		Color = trim,
	}, STUDS).Parent =
		model
	local base = part(
		{ Name = "Base", Size = SIZE, CFrame = origin * CFrame.new(0, top / 2, 0), Color = STONE },
		STUDS
	)
	base.Parent = model
	model.PrimaryPart = base

	part({
		Name = "Carpet",
		Size = Vector3.new(CARPET_WIDTH, 0.2, SIZE.Z),
		CFrame = origin * CFrame.new(0, top + 0.1, 0),
		Color = CARPET,
	}, STUDS).Parent =
		model
	-- Carpeted ramp up to the entrance (a wedge rises toward +Z).
	part({
		ClassName = "WedgePart",
		Name = "Ramp",
		Size = Vector3.new(CARPET_WIDTH, top, RAMP_LENGTH),
		CFrame = origin * CFrame.new(0, top / 2, -half.Z - RAMP_LENGTH / 2),
		Color = CARPET,
	}, STUDS).Parent =
		model

	local spawnPad = part({
		Name = "Spawn",
		Size = Vector3.new(6, 0.2, 6),
		CFrame = origin * CFrame.new(0, top + 0.25, -half.Z + 6),
		Color = Color3.new(1, 1, 1),
		Material = Enum.Material.Neon,
		Transparency = 0.6,
		CanCollide = false,
	})
	spawnPad.Parent = model

	-- Upper floors: a deck with its own carpet, held up by the corner towers (buildWalls).
	for floor = 2, FLOORS do
		local y = top + (floor - 1) * FLOOR_HEIGHT
		part({
			Name = `Deck{floor}`,
			Size = Vector3.new(SIZE.X, 1, SIZE.Z),
			CFrame = origin * CFrame.new(0, y - 0.5, 0),
			Color = STONE,
		}, STUDS).Parent =
			model
		part({
			Name = `Carpet{floor}`,
			Size = Vector3.new(CARPET_WIDTH, 0.2, SIZE.Z),
			CFrame = origin * CFrame.new(0, y + 0.1, 0),
			Color = CARPET,
		}, STUDS).Parent =
			model
		-- A trim-colored edge so it's clear where the deck ends.
		part({
			Name = "DeckEdge",
			Size = Vector3.new(SIZE.X + 1, 0.6, SIZE.Z + 1),
			CFrame = origin * CFrame.new(0, y - 1.3, 0),
			Color = trim,
		}, STUDS).Parent =
			model
		-- Ceiling lamps under the deck, so the floor below isn't dark: one over each column of
		-- pedestals and one over the carpet, in each third of the base.
		for _, x in { -COLUMN_X, 0, COLUMN_X } do
			for _, z in { -SIZE.Z / 3, 0, SIZE.Z / 3 } do
				local lamp = part({
					Name = "CeilingLamp",
					Size = Vector3.new(6, 0.3, 4),
					CFrame = origin * CFrame.new(x, y - 1.75, z),
					Color = CEILING_LIGHT,
					Material = Enum.Material.Neon,
					CanCollide = false,
				})
				local light = Instance.new("PointLight")
				light.Color = CEILING_LIGHT
				light.Range = 18
				light.Brightness = 0.6
				light.Shadows = false
				light.Parent = lamp
				lamp.Parent = model
			end
		end
	end

	-- An elevator at the back of each floor's carpet.
	local elevators: { BasePart } = {}
	local floorSpawns: { CFrame } = {}
	for floor = 1, FLOORS do
		local y = top + (floor - 1) * FLOOR_HEIGHT
		local elevator = part({
			Name = `Elevator{floor}`,
			Size = Vector3.new(8, 7, 2),
			CFrame = origin * CFrame.new(0, y + 3.5, half.Z - 2),
			Color = Color3.fromRGB(90, 200, 255),
			Material = Enum.Material.Neon,
			Transparency = 0.3,
		})
		elevator:SetAttribute("Floor", floor)
		elevator.Parent = model
		for _, direction in { "Up", "Down" } do
			if (direction == "Up" and floor < FLOORS) or (direction == "Down" and floor > 1) then
				local prompt = Instance.new("ProximityPrompt")
				prompt.Name = direction
				prompt.ActionText = if direction == "Up" then "Go up" else "Go down"
				prompt.ObjectText = `Floor {if direction == "Up" then floor + 1 else floor - 1}`
				-- E, unless this floor has both buttons; then going down is Q.
				prompt.KeyboardKeyCode = if direction == "Down" and floor < FLOORS
					then Enum.KeyCode.Q
					else Enum.KeyCode.E
				prompt.HoldDuration = 0
				prompt.MaxActivationDistance = 10
				prompt.RequiresLineOfSight = false
				prompt.Parent = elevator
			end
		end
		table.insert(floorSpawns, origin * CFrame.new(0, y + 3, half.Z - 8)) -- facing the front
		table.insert(elevators, elevator)
	end

	local slots: { BasePart } = {}
	local cashPads: { BasePart } = {}
	local padLabels: { TextLabel } = {}
	for i = 1, Settings.MaxSlots do
		local floor = (i - 1) // Settings.SlotsPerFloor
		local onFloor = (i - 1) % Settings.SlotsPerFloor
		local z = -half.Z + FIRST_ROW + (onFloor // 2) * ROW_PITCH
		local side = if onFloor % 2 == 0 then -1 else 1
		local y = top + floor * FLOOR_HEIGHT
		-- Turned so the brainrot on it faces the carpet.
		local slot = part({
			Name = `Slot{#slots + 1}`,
			Size = PEDESTAL,
			CFrame = origin
				* CFrame.new(side * COLUMN_X, y + PEDESTAL.Y / 2, z)
				* CFrame.Angles(0, side * math.pi / 2, 0),
		}, STUDS)
		slot.Parent = model
		table.insert(slots, slot)

		local pad = part({
			Name = `CashPad{#slots}`,
			Size = CASH_PAD,
			CFrame = origin * CFrame.new(side * PAD_X, y + CASH_PAD.Y / 2, z),
			Color = PAD_COLOR,
			Material = Enum.Material.Neon,
			Transparency = 1, -- shown only once the slot is open (CollectService)
			CanCollide = false,
		})
		pad.Parent = model
		table.insert(cashPads, pad)
		local gui = Instance.new("BillboardGui")
		gui.Size = UDim2.fromScale(5, 1.6)
		gui.StudsOffsetWorldSpace = Vector3.new(0, 1.4, 0)
		gui.MaxDistance = 60
		gui.Parent = pad
		local label = Instance.new("TextLabel")
		label.Size = UDim2.fromScale(1, 1)
		label.BackgroundTransparency = 1
		label.Font = Enum.Font.FredokaOne
		label.TextScaled = true
		label.TextColor3 = Color3.fromRGB(140, 255, 150)
		label.TextStrokeTransparency = 0.1
		label.Text = ""
		label.Parent = gui
		table.insert(padLabels, label)
	end

	-- The sign hangs high over the open front, just under the floor above, well clear of heads.
	buildWalls(model, origin, trim, top)
	local signHeight = 3.5
	local signY = top + FLOOR_HEIGHT - 1.6 - signHeight / 2
	local sign = part({
		Name = "Sign",
		Size = Vector3.new(CARPET_WIDTH + 6, signHeight, 0.6),
		CFrame = origin * CFrame.new(0, signY, -half.Z - 0.2),
		Color = trim,
	})
	sign.Parent = model

	model.Parent = parent
	return {
		index = index,
		model = model,
		spawn = spawnPad,
		slots = slots,
		signLabels = {
			addSignFace(sign, Enum.NormalId.Front),
			addSignFace(sign, Enum.NormalId.Back),
		},
		cashPads = cashPads,
		padLabels = padLabels,
		elevators = elevators,
		floorSpawns = floorSpawns,
		owner = nil,
	}
end

return { build = build }
