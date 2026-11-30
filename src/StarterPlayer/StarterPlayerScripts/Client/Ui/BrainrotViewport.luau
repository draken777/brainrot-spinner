--!strict
-- Shows a brainrot's 3D model inside a UI frame. Models are built once per brainrot and variant,
-- then cloned.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Brainrots = require(ReplicatedStorage.Shared.Config.Brainrots)
local BrainrotModel = require(ReplicatedStorage.Shared.Models.BrainrotModel)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)

local TURN = CFrame.Angles(0, math.rad(25), 0) -- three-quarter view, face still visible

local templates: { [string]: Model } = {}

local function template(def: Brainrots.BrainrotDef, variant: Variants.VariantDef?): Model
	local key = if variant then Variants.key(def.id, variant.id) else def.id
	local model = templates[key]
	if not model then
		local built = BrainrotModel.buildPreview(def, variant)
		built:PivotTo(TURN)
		templates[key] = built
		model = built
	end
	return model
end

-- Shows `def` in an existing viewport, replacing the brainrot it had, and frames the camera on it.
-- Reusing one viewport this way has no blank frame, unlike building a new one.
local function setModel(
	viewport: ViewportFrame,
	def: Brainrots.BrainrotDef,
	variant: Variants.VariantDef?
)
	local old = viewport:FindFirstChildOfClass("Model")
	if old then
		old:Destroy()
	end
	local model = template(def, variant):Clone()
	model.Parent = viewport

	-- The models face -Z, so the camera sits in front of them, a little above.
	local boxCFrame, boxSize = model:GetBoundingBox()
	-- Back off by the full depth too, so long models (planes, sharks) don't clip the camera.
	local reach = math.max(boxSize.X, boxSize.Y) * 1.25 + boxSize.Z
	local camera = viewport.CurrentCamera
	if not camera then
		local made = Instance.new("Camera")
		made.FieldOfView = 40
		made.Parent = viewport
		viewport.CurrentCamera = made
		camera = made
	end
	(camera :: Camera).CFrame = CFrame.lookAt(
		boxCFrame.Position + Vector3.new(0, boxSize.Y * 0.25, -reach),
		boxCFrame.Position
	)
end

-- Creates a ViewportFrame showing the brainrot, framed to fit, inside `parent`.
local function create(
	def: Brainrots.BrainrotDef,
	parent: Instance,
	position: UDim2,
	size: UDim2,
	variant: Variants.VariantDef?
): ViewportFrame
	local viewport = Instance.new("ViewportFrame")
	viewport.Position = position
	viewport.Size = size
	viewport.BackgroundTransparency = 1
	viewport.Ambient = Color3.fromRGB(200, 200, 200)
	viewport.LightColor = Color3.new(1, 1, 1)
	viewport.LightDirection = Vector3.new(-1, -1, 1)
	setModel(viewport, def, variant)
	viewport.Parent = parent
	return viewport
end

return { create = create, setModel = setModel }
