--!strict
-- Places the 3D shop buildings (assets/models/shops.py, set up in ServerStorage.ShopMeshes.<id>
-- by import_shops.luau). Templates stand on their ground point with the front facing -Z; the game's
-- buildings face +Z of their frame, so they are turned around. Returns nil when a template is
-- missing, and the builders fall back to the old part-built look.
local ServerStorage = game:GetService("ServerStorage")

local ShopModels = {}

local TURN = CFrame.Angles(0, math.pi, 0)

function ShopModels.place(id: string, parent: Instance, frame: CFrame): Model?
	local folder = ServerStorage:FindFirstChild("ShopMeshes")
	local template = folder and folder:FindFirstChild(id)
	if not (template and template:IsA("Model")) then
		return nil
	end
	local model = template:Clone()
	model:PivotTo(frame * TURN)
	model.Parent = parent
	return model
end

-- Height of the model's top above the frame's ground, for placing the floating label.
function ShopModels.height(model: Model, frame: CFrame): number
	local cf, size = model:GetBoundingBox()
	return (cf.Position.Y + size.Y / 2) - frame.Position.Y
end

return ShopModels
