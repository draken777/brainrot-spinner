--!strict
-- Builds a brainrot's part-based model from its Look (see Shared/Config/Brainrots). Shared so the
-- client can build previews too.
-- The model's pivot is the bottom center, so PivotTo a slot's top surface to place it.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Brainrots = require(ReplicatedStorage.Shared.Config.Brainrots)
local Rarities = require(ReplicatedStorage.Shared.Config.Rarities)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)
local BrainrotParts = require(script.Parent.BrainrotParts)

local TAG = "Brainrot"
local FUSION_SCALE = 0.85 -- each half of a fused brainrot
local FUSION_TURN = math.rad(18) -- the halves turn a little toward each other
local HALO_COLOR = Color3.fromRGB(255, 225, 110)
local WHITE, BLACK = Color3.new(1, 1, 1), Color3.new(0, 0, 0)

local part, shaped = BrainrotParts.part, BrainrotParts.shaped

local function label(parent: Instance, text: string, color: Color3, order: number)
	local textLabel = Instance.new("TextLabel")
	textLabel.Size = UDim2.fromScale(1, 0.5)
	textLabel.Position = UDim2.fromScale(0, (order - 1) * 0.5)
	textLabel.BackgroundTransparency = 1
	textLabel.Font = Enum.Font.FredokaOne
	textLabel.TextScaled = true
	textLabel.TextColor3 = color
	textLabel.TextStrokeTransparency = 0.2
	textLabel.Text = text
	textLabel.Parent = parent
end

-- Leg spots under the body for 1-6 legs.
local function legOffsets(count: number, size: Vector3): { Vector3 }
	local x, z = size.X, size.Z
	if count == 1 then
		return { Vector3.zero }
	elseif count == 2 then
		return { Vector3.new(-x * 0.25, 0, 0), Vector3.new(x * 0.25, 0, 0) }
	elseif count == 3 then
		return {
			Vector3.new(-x * 0.28, 0, -z * 0.15),
			Vector3.new(x * 0.28, 0, -z * 0.15),
			Vector3.new(0, 0, z * 0.25),
		}
	elseif count == 4 then
		return {
			Vector3.new(-x * 0.3, 0, -z * 0.28),
			Vector3.new(x * 0.3, 0, -z * 0.28),
			Vector3.new(-x * 0.3, 0, z * 0.28),
			Vector3.new(x * 0.3, 0, z * 0.28),
		}
	end
	local result = {}
	local radius = math.min(x, z) * 0.35
	for i = 1, count do
		local angle = (i / count) * math.pi * 2
		table.insert(result, Vector3.new(math.cos(angle) * radius, 0, math.sin(angle) * radius))
	end
	return result
end

local function addLegs(model: Model, look: Brainrots.Look, legLength: number)
	local legs = look.legs
	if not legs then
		return
	end
	local size = look.body.size
	local width = math.max(0.35, math.min(size.X, size.Z) * 0.16)
	for _, offset in legOffsets(legs.count, size) do
		part(model, {
			Name = "Leg",
			Size = Vector3.new(width, legLength, width),
			CFrame = CFrame.new(offset + Vector3.new(0, legLength / 2, 0)),
			Color = legs.color,
		})
		if legs.shoes then
			local shoe = CFrame.new(offset + Vector3.new(0, 0.22, -width * 0.4))
			part(model, {
				Name = "Shoe",
				Size = Vector3.new(width * 1.6, 0.45, width * 2.4),
				CFrame = shoe,
				Color = legs.shoes,
			})
		end
	end
end

local function addStripes(model: Model, look: Brainrots.Look, body: CFrame, color: Color3)
	local s = look.body.size
	for _, t in { -0.25, 0, 0.25 } do
		if look.body.shape == "Ball" then
			-- A disc slicing the ball, sized to poke just past its surface.
			local d = s.Y * math.sqrt(1 - (2 * t) ^ 2) + 0.1
			part(model, {
				Shape = Enum.PartType.Cylinder,
				Size = Vector3.new(0.25, d, d),
				CFrame = body * CFrame.new(0, 0, t * s.Z) * CFrame.Angles(0, math.rad(90), 0),
				Color = color,
			})
		elseif look.body.shape == "Cylinder" then
			shaped(
				model,
				"Cylinder",
				Vector3.new(s.X + 0.1, 0.3, s.Z + 0.1),
				body * CFrame.new(0, t * s.Y, 0),
				color
			)
		else
			part(model, {
				Size = Vector3.new(s.X + 0.1, s.Y + 0.1, 0.25),
				CFrame = body * CFrame.new(0, 0, t * s.Z),
				Color = color,
			})
		end
	end
end

local function addFace(model: Model, look: Brainrots.Look, f: BrainrotParts.Frame)
	local fs, face = f.faceSize, f.face
	local front = -fs.Z * 0.42
	local eye = math.min(fs.X, fs.Y) * 0.26
	for _, side in { -1, 1 } do
		local at = face * CFrame.new(side * fs.X * 0.2, fs.Y * 0.12, front)
		part(model, {
			Name = "Eye",
			Shape = Enum.PartType.Ball,
			Size = Vector3.one * eye,
			CFrame = at,
			Color = WHITE,
		})
		part(model, {
			Name = "Pupil",
			Shape = Enum.PartType.Ball,
			Size = Vector3.one * eye * 0.5,
			CFrame = at * CFrame.new(0, 0, -eye * 0.35),
			Color = BLACK,
		})
	end

	local snout = look.snout
	if snout then
		local size = Vector3.new(fs.X * 0.45, fs.Y * 0.3, snout.length)
		part(model, {
			Name = "Snout",
			Size = size,
			CFrame = face * CFrame.new(0, -fs.Y * 0.15, front - snout.length / 2 + 0.1),
			Color = snout.color,
		})
	else
		part(model, {
			Name = "Mouth",
			Size = Vector3.new(fs.X * 0.3, fs.Y * 0.06, 0.1),
			CFrame = face * CFrame.new(0, -fs.Y * 0.15, front),
			Color = Color3.fromRGB(40, 20, 20),
		})
	end

	local ears = look.ears
	if ears then
		for _, side in { -1, 1 } do
			if ears.long then
				local at = face * CFrame.new(side * fs.X * 0.3, fs.Y * 0.6, 0)
				part(model, {
					Name = "Ear",
					Size = Vector3.new(fs.X * 0.18, fs.Y * 0.55, fs.Z * 0.15),
					CFrame = at,
					Color = ears.color,
				})
			else
				local at = face * CFrame.new(side * fs.X * 0.38, fs.Y * 0.4, 0)
				part(model, {
					Name = "Ear",
					Shape = Enum.PartType.Ball,
					Size = Vector3.one * fs.X * 0.32,
					CFrame = at,
					Color = ears.color,
				})
			end
		end
	end
end

local function addBodyExtras(model: Model, look: Brainrots.Look, body: CFrame)
	local s = look.body.size
	if look.tail then
		local length = s.Z * 0.5
		local at = body
			* CFrame.new(0, 0, s.Z / 2 + length / 2 - 0.3)
			* CFrame.Angles(math.rad(30), 0, 0)
		part(
			model,
			{ Name = "Tail", Size = Vector3.new(0.4, 0.4, length), CFrame = at, Color = look.tail }
		)
	end
	if look.wings then
		for _, side in { -1, 1 } do
			local at = body * CFrame.new(side * (s.X * 0.9 - 0.2), s.Y * 0.1, 0)
			part(model, {
				Name = "Wing",
				Size = Vector3.new(s.X * 0.9, 0.25, s.Z * 0.45),
				CFrame = at,
				Color = look.wings,
			})
		end
	end
	if look.fin then
		local height = s.Y * 0.45
		part(model, {
			ClassName = "WedgePart",
			Name = "Fin",
			Size = Vector3.new(0.3, height, s.Z * 0.35),
			CFrame = body * CFrame.new(0, s.Y / 2 + height / 2 - 0.2, 0),
			Color = look.fin,
		})
	end
end

-- Face parts keep their colors so a recolored brainrot still looks like itself.
local KEEP_COLOR = { Eye = true, Pupil = true, Mouth = true, Brow = true, Teeth = true }

-- Rainbow parts start on these colors in order; on clients RainbowController then cycles them.
local RAINBOW = {
	Color3.fromRGB(255, 0, 0),
	Color3.fromRGB(255, 130, 0),
	Color3.fromRGB(255, 230, 0),
	Color3.fromRGB(0, 210, 60),
	Color3.fromRGB(0, 130, 255),
	Color3.fromRGB(80, 0, 220),
	Color3.fromRGB(170, 0, 255),
}
local RAINBOW_TAG = "RainbowPart"

-- Recolors a built model for its variant: one tint (and material) over every part, or the
-- rainbow colors part by part for Rainbow.
local function applyVariant(model: Model, variant: Variants.VariantDef)
	if variant.id == Variants.NORMAL then
		return
	end
	local i = 0
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") and not KEEP_COLOR[descendant.Name] then
			i += 1
			if variant.rainbow then
				-- Striped meshes name their bands <Part>_<n>, 1 at the top: one rainbow color per band.
				local band = tonumber(string.match(descendant.Name, "_(%d+)$"))
				local slot = (if band then band - 1 else i - 1) % #RAINBOW
				descendant.Color = RAINBOW[slot + 1]
				descendant.Material = Enum.Material.SmoothPlastic
				descendant:SetAttribute("RainbowOffset", slot / #RAINBOW)
				CollectionService:AddTag(descendant, RAINBOW_TAG)
			else
				descendant.Color = descendant.Color:Lerp(variant.color, 0.7)
				descendant.Material = variant.material or descendant.Material
			end
		end
	end
end

-- Imported 3D models live in ReplicatedStorage.BrainrotMeshes, one Model per brainrot id (made
-- with assets/models/make_models.py). Each stands on the origin, faces -Z and has its PrimaryPart set.
local function meshTemplate(id: string): Model?
	local folder = ReplicatedStorage:FindFirstChild("BrainrotMeshes")
	local template = folder and folder:FindFirstChild(id)
	if template and template:IsA("Model") and template.PrimaryPart then
		return template
	end
	return nil
end

local function cloneMesh(def: Brainrots.BrainrotDef, template: Model): (Model, number)
	local model = template:Clone()
	model.Name = def.displayName
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			descendant.Anchored = true
			descendant.CanCollide = false
		end
	end
	local body = model.PrimaryPart :: BasePart
	body.PivotOffset = body.CFrame:Inverse()
	local boxCFrame, boxSize = model:GetBoundingBox()
	return model, boxCFrame.Position.Y + boxSize.Y / 2
end

local buildPreview: (def: Brainrots.BrainrotDef, variant: Variants.VariantDef?) -> (Model, number)

-- A fused brainrot: its two halves side by side, turned toward each other, on a glowing golden
-- disc. An invisible Core part at the bottom center is the PrimaryPart.
local function buildFusion(def: Brainrots.BrainrotDef, halves: { string }): (Model, number)
	local model = Instance.new("Model")
	model.Name = def.displayName
	local built: { Model } = {}
	local widths: { number } = {}
	for i, id in halves do
		local half = buildPreview(Brainrots.byId[id])
		half:ScaleTo(FUSION_SCALE)
		local _, size = half:GetBoundingBox()
		built[i] = half
		widths[i] = math.max(size.X, size.Z)
	end
	local total = widths[1] + widths[2]
	local x = -total / 2
	local top = 0
	for i, half in built do
		local side = if i == 1 then 1 else -1
		half:PivotTo(CFrame.new(x + widths[i] / 2, 0, 0) * CFrame.Angles(0, side * FUSION_TURN, 0))
		x += widths[i]
		local box, size = half:GetBoundingBox()
		top = math.max(top, box.Position.Y + size.Y / 2)
		for _, child in half:GetChildren() do
			child.Parent = model
		end
		half:Destroy()
	end
	local radius = total / 2 + 0.5
	part(model, {
		Name = "Halo",
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(0.3, radius * 2, radius * 2),
		CFrame = CFrame.new(0, 0.15, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = HALO_COLOR,
		Material = Enum.Material.Neon,
		Transparency = 0.35,
	})
	local core = part(model, {
		Name = "Core",
		Size = Vector3.new(total, 1, 2),
		CFrame = CFrame.new(0, 0.5, 0),
		Transparency = 1,
	})
	core.CanQuery = true
	model.PrimaryPart = core
	core.PivotOffset = core.CFrame:Inverse()
	return model, top
end

-- Just the character, with no label or effects. Used for previews like the rolling animation.
-- Also returns the model's height.
function buildPreview(def: Brainrots.BrainrotDef, variant: Variants.VariantDef?): (Model, number)
	if def.fusionOf then
		local model, top = buildFusion(def, def.fusionOf)
		if variant then
			applyVariant(model, variant)
		end
		return model, top
	end
	local mesh = meshTemplate(def.id)
	if mesh then
		local model, top = cloneMesh(def, mesh)
		if variant then
			applyVariant(model, variant)
		end
		return model, top
	end

	local look = def.look
	local model = Instance.new("Model")
	model.Name = def.displayName

	local legLength = if look.legs then look.legs.length else 0
	local bodySize = look.body.size
	local bodyCFrame = CFrame.new(0, legLength + bodySize.Y / 2, 0)
	local body =
		shaped(model, look.body.shape, bodySize, bodyCFrame, look.body.color, look.body.material)
	body.Name = "Body"
	body.CanQuery = true
	model.PrimaryPart = body

	local top = legLength + bodySize.Y
	local face, faceSize = bodyCFrame, bodySize
	local head = look.head
	if head then
		local neck = look.neck or 0
		local headY = top + neck + head.size.Y * (if neck > 0 then 0.5 else 0.25)
		face = CFrame.new(0, headY, -bodySize.Z * 0.25)
		faceSize = head.size
		if neck > 0 then
			local w = head.size.X * 0.45
			part(model, {
				Name = "Neck",
				Size = Vector3.new(w, neck + 0.4, w),
				CFrame = CFrame.new(0, top + neck / 2, -bodySize.Z * 0.25),
				Color = head.color,
			})
		end
		shaped(model, head.shape, head.size, face, head.color, head.material).Name = "Head"
		top = math.max(top, headY + head.size.Y / 2)
	end

	local frame: BrainrotParts.Frame =
		{ body = bodyCFrame, bodySize = bodySize, face = face, faceSize = faceSize }
	addLegs(model, look, legLength)
	if look.stripes then
		addStripes(model, look, bodyCFrame, look.stripes)
	end
	addFace(model, look, frame)
	addBodyExtras(model, look, bodyCFrame)
	for name, value in look.props or {} do
		BrainrotParts.addProp(model, name, value, frame)
	end

	-- A model with a PrimaryPart pivots around that part, so move the body's pivot to the
	-- model's bottom center (unrotated). Otherwise upright cylinders tip over when placed.
	body.PivotOffset = body.CFrame:Inverse()
	if variant then
		applyVariant(model, variant)
	end
	return model, top
end

-- The full brainrot for a base: the character plus its name/income label and rarity effects.
local function build(
	def: Brainrots.BrainrotDef,
	incomeText: string,
	variant: Variants.VariantDef?
): Model
	local rarity = Rarities[def.rarity]
	local model, top = buildPreview(def, variant)
	local special = if variant and variant.id ~= Variants.NORMAL then variant else nil
	local body = model.PrimaryPart :: BasePart

	local gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromScale(8, 2)
	gui.StudsOffsetWorldSpace = Vector3.new(0, top - body.Position.Y + 2, 0)
	gui.MaxDistance = 60
	gui.Parent = body
	if special then
		label(gui, `{special.displayName} {def.displayName}`, special.color, 1)
	else
		label(gui, def.displayName, rarity.color, 1)
	end
	label(gui, incomeText, Color3.fromRGB(120, 255, 120), 2)

	if rarity.glow then
		local light = Instance.new("PointLight")
		light.Color = rarity.color
		light.Brightness = 1.5
		light.Range = 10
		light.Parent = body
	end
	if rarity.particles > 0 then
		local emitter = Instance.new("ParticleEmitter")
		emitter.Color = ColorSequence.new(rarity.color)
		emitter.LightEmission = 1
		emitter.Rate = rarity.particles
		emitter.Lifetime = NumberRange.new(1, 1.6)
		emitter.Speed = NumberRange.new(1, 2.5)
		emitter.SpreadAngle = Vector2.new(180, 180)
		emitter.Size = NumberSequence.new(0.35, 0)
		emitter.Parent = body
	end

	if special then
		-- Variants sparkle in their own color, so they stand out on the base.
		local sparkles = Instance.new("ParticleEmitter")
		sparkles.Color = if special.rainbow
			then ColorSequence.new(Color3.fromRGB(255, 80, 80), Color3.fromRGB(80, 160, 255))
			else ColorSequence.new(special.color)
		sparkles.LightEmission = 1
		sparkles.Rate = 4
		sparkles.Lifetime = NumberRange.new(0.8, 1.4)
		sparkles.Speed = NumberRange.new(0.5, 1.5)
		sparkles.SpreadAngle = Vector2.new(180, 180)
		sparkles.Size = NumberSequence.new(0.3, 0)
		sparkles.Parent = body
	end

	CollectionService:AddTag(model, TAG)
	return model
end

return { build = build, buildPreview = buildPreview, TAG = TAG, RAINBOW_TAG = RAINBOW_TAG }
