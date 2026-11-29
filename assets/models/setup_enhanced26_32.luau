--!strict
-- Sets up every enhanced brainrot that has been imported (File > Import 3D of enhanced26-32.fbx),
-- wherever it landed in Workspace. Duplicate imports are removed. Safe to run more than once.
local COLORS: { [string]: { [string]: { number } } } = {
	el_bobrito_de_kurvito = { Eye = { 250, 250, 250, 0.0 }, Pupil = { 15, 15, 15, 0.0 }, Mouth = { 60, 15, 15, 0.0 }, Brow = { 50, 30, 20, 0.0 }, Teeth = { 250, 250, 250, 0.0 }, Fur = { 130, 35, 35, 0.0 }, Face = { 170, 60, 55, 0.0 }, Horns = { 30, 30, 30, 0.0 }, Wing = { 70, 20, 25, 0.0 }, Bone = { 45, 12, 15, 0.0 }, Fork = { 60, 60, 70, 0.0 }, Flame = { 255, 130, 40, 0.0 }, Core = { 255, 220, 80, 0.0 }, Nose = { 40, 20, 20, 0.0 } },
	frulli_frulla = { Eye = { 250, 250, 250, 0.0 }, Pupil = { 15, 15, 15, 0.0 }, Body = { 35, 35, 45, 0.0 }, Orange = { 250, 140, 40, 0.0 }, OrangeDark = { 215, 105, 25, 0.0 }, Chest = { 235, 235, 240, 0.0 }, ChestShade = { 210, 210, 220, 0.0 }, Goggles = { 200, 205, 215, 0.0 }, Lens = { 150, 210, 240, 0.4 }, Strap = { 120, 70, 40, 0.0 }, Scarf = { 250, 250, 245, 0.0 }, Claws = { 60, 50, 45, 0.0 } },
	gorillo_watermellondrillo = { Eye = { 250, 250, 250, 0.0 }, Pupil = { 15, 15, 15, 0.0 }, Mouth = { 60, 15, 15, 0.0 }, Brow = { 50, 30, 20, 0.0 }, Teeth = { 250, 250, 250, 0.0 }, Melon = { 70, 170, 70, 0.0 }, Dark = { 30, 90, 30, 0.0 }, Flesh = { 240, 70, 80, 0.0 }, Rind = { 235, 245, 200, 0.0 }, Seeds = { 30, 25, 25, 0.0 }, Fur = { 60, 60, 65, 0.0 }, Face = { 110, 105, 110, 0.0 }, Silver = { 150, 150, 160, 0.0 }, Nails = { 50, 48, 52, 0.0 } },
	orangutini_ananasini = { Eye = { 250, 250, 250, 0.0 }, Pupil = { 15, 15, 15, 0.0 }, Mouth = { 60, 15, 15, 0.0 }, Brow = { 50, 30, 20, 0.0 }, Pine = { 240, 200, 60, 0.0 }, Bumps = { 200, 145, 40, 0.0 }, Spike = { 150, 100, 30, 0.0 }, Fur = { 200, 100, 40, 0.0 }, Face = { 230, 170, 120, 0.0 }, Shag = { 170, 80, 30, 0.0 }, Leaves = { 60, 150, 60, 0.0 }, Sprout = { 110, 190, 80, 0.0 }, Vein = { 40, 110, 40, 0.0 } },
	rhino_toasterino = { Eye = { 250, 250, 250, 0.0 }, Pupil = { 15, 15, 15, 0.0 }, Mouth = { 60, 15, 15, 0.0 }, Brow = { 50, 30, 20, 0.0 }, Metal = { 190, 190, 200, 0.0 }, Dark = { 60, 60, 70, 0.0 }, Chrome = { 240, 242, 250, 0.0 }, Toast = { 235, 190, 120, 0.0 }, Crust = { 170, 110, 50, 0.0 }, Burnt = { 140, 85, 40, 0.0 }, Butter = { 255, 230, 120, 0.0 }, Knob = { 200, 60, 50, 0.0 }, Skin = { 130, 130, 140, 0.0 }, Horn = { 240, 235, 220, 0.0 }, Wrinkle = { 105, 105, 115, 0.0 } },
	talpa_di_ferro = { Eye = { 250, 250, 250, 0.0 }, Pupil = { 15, 15, 15, 0.0 }, Brow = { 50, 30, 20, 0.0 }, Teeth = { 250, 250, 250, 0.0 }, Iron = { 115, 115, 125, 0.0 }, Plates = { 85, 85, 95, 0.0 }, Rivets = { 160, 160, 170, 0.0 }, Nose = { 240, 150, 160, 0.0 }, Drill = { 200, 200, 210, 0.0 }, Lamp = { 230, 190, 50, 0.0 }, Light = { 255, 250, 200, 0.0 }, Helmet = { 240, 200, 40, 0.0 }, Smoke = { 200, 200, 205, 0.35 } },
	u_din_din_dun = { Eye = { 250, 250, 250, 0.0 }, Pupil = { 15, 15, 15, 0.0 }, Mouth = { 60, 15, 15, 0.0 }, Brow = { 50, 30, 20, 0.0 }, Teeth = { 250, 250, 250, 0.0 }, Fur = { 95, 62, 40, 0.0 }, Face = { 175, 125, 85, 0.0 }, Drum = { 200, 60, 50, 0.0 }, Drumhead = { 245, 235, 210, 0.0 }, Band = { 240, 200, 60, 0.0 }, Gold = { 215, 170, 50, 0.0 }, Rope = { 250, 245, 230, 0.0 }, Stick = { 200, 150, 90, 0.0 } },
}

local folder = game.ReplicatedStorage:FindFirstChild("BrainrotMeshes") :: Folder
local report = {}
for id, colors in COLORS do
	local copies = {}
	for _, d in workspace:GetDescendants() do
		if d:IsA("MeshPart") and string.sub(d.Name, 1, #id + 2) == id .. "__" then
			local top: Instance = d
			while top.Parent and top.Parent ~= workspace do
				top = top.Parent :: Instance
			end
			if not table.find(copies, top) then
				table.insert(copies, top)
			end
		end
	end
	if #copies == 0 then
		continue
	end
	for i = 2, #copies do
		copies[i]:Destroy()
	end
	local source = copies[1]
	local model = Instance.new("Model")
	model.Name = id
	for _, part in source:GetDescendants() do
		if part:IsA("MeshPart") and string.sub(part.Name, 1, #id + 2) == id .. "__" then
			local rest = string.sub(part.Name, #id + 3)
			local c = colors[string.match(rest, "^(%a+)") :: string]
			part.Name = rest
			part.Anchored = true
			part.CanCollide = false
			part.CanTouch = false
			part.CollisionFidelity = Enum.CollisionFidelity.Box
			part.Material = Enum.Material.SmoothPlastic
			if c then
				part.Color = Color3.fromRGB(c[1], c[2], c[3])
				part.Transparency = c[4]
			end
			part.Parent = model
		end
	end
	local cf, size = model:GetBoundingBox()
	local shift = Vector3.new(cf.Position.X, cf.Position.Y - size.Y / 2, cf.Position.Z)
	local best, bestVolume = nil, 0
	for _, part in model:GetChildren() do
		if part:IsA("BasePart") then
			part.Position -= shift
			local volume = part.Size.X * part.Size.Y * part.Size.Z
			if string.match(part.Name, "_%d+$") and volume > bestVolume then
				best, bestVolume = part, volume
			end
		end
	end
	model.WorldPivot = CFrame.new()
	model.PrimaryPart = best
	local old = folder:FindFirstChild(id)
	if old then
		old:Destroy()
	end
	model.Parent = folder
	if #source:GetDescendants() == 0 then
		source:Destroy()
	end
	table.insert(report, id .. " (" .. #model:GetChildren() .. " parts)")
end
return "set up " .. #report .. ": " .. table.concat(report, ", ")
