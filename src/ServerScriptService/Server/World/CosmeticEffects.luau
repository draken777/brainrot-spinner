--!strict
-- Puts a player's equipped cosmetics (Config/Cosmetics) on their character: a Trail between two
-- attachments for trails, a low-rate ParticleEmitter on an attachment for auras. Built on the
-- server, so every player sees them. Everything made here is tagged with the COSMETIC attribute
-- on the HumanoidRootPart, so clear() finds and removes all of it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cosmetics = require(ReplicatedStorage.Shared.Config.Cosmetics)

local CosmeticEffects = {}

local COSMETIC = "Cosmetic" -- attribute on everything this module adds
local BEHIND = 0.6 -- studs behind the root, so the trail comes off the back

-- Names `instance`, marks it as a cosmetic and parents it.
local function tag(instance: Instance, name: string, parent: Instance)
	instance.Name = name
	instance:SetAttribute(COSMETIC, true)
	instance.Parent = parent
end

local function attachment(root: BasePart, name: string, position: Vector3): Attachment
	local made = Instance.new("Attachment")
	made.Position = position
	tag(made, name, root)
	return made
end

local function addTrail(root: BasePart, look: Cosmetics.TrailLook)
	local top = attachment(root, "CosmeticTrailTop", Vector3.new(0, look.width / 2, BEHIND))
	local bottom = attachment(root, "CosmeticTrailBottom", Vector3.new(0, -look.width / 2, BEHIND))
	local trail = Instance.new("Trail")
	trail.Attachment0 = top
	trail.Attachment1 = bottom
	trail.FaceCamera = true
	trail.Lifetime = look.lifetime
	trail.MinLength = 0.1 -- standing still leaves nothing behind
	trail.Color = Cosmetics.sequence(look.colors)
	trail.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.15),
		NumberSequenceKeypoint.new(1, 1),
	})
	trail.WidthScale = NumberSequence.new(1, 0.3) -- thins toward the tail
	trail.LightEmission = look.glow
	trail.LightInfluence = 1 - look.glow
	tag(trail, "CosmeticTrail", top)
end

local function addAura(root: BasePart, look: Cosmetics.AuraLook)
	local at = attachment(root, "CosmeticAura", Vector3.new(0, look.offsetY, 0))
	local emitter = Instance.new("ParticleEmitter")
	emitter.Texture = look.texture
	emitter.Color = Cosmetics.sequence(look.colors)
	emitter.Rate = look.rate
	emitter.Lifetime = NumberRange.new(look.lifetime * 0.75, look.lifetime)
	emitter.Speed = NumberRange.new(look.speed * 0.5, look.speed)
	emitter.SpreadAngle = Vector2.new(180, 180) -- every direction (shapes misbehave on attachments)
	emitter.Acceleration = Vector3.new(0, look.rise, 0)
	emitter.Drag = 1
	emitter.Rotation = NumberRange.new(0, 360)
	emitter.RotSpeed = NumberRange.new(-60, 60)
	-- Grow in and shrink out, and fade at both ends, so nothing pops.
	emitter.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.25, look.size),
		NumberSequenceKeypoint.new(1, 0),
	})
	emitter.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, 0.2),
		NumberSequenceKeypoint.new(1, 1),
	})
	emitter.LightEmission = look.glow
	emitter.LightInfluence = 0
	tag(emitter, "CosmeticAura", at)
end

-- Removes every cosmetic from the character.
function CosmeticEffects.clear(character: Model)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root then
		return
	end
	for _, child in root:GetChildren() do
		if child:GetAttribute(COSMETIC) then
			for _, emitter in child:GetDescendants() do
				if emitter:IsA("ParticleEmitter") then
					emitter.Enabled = false
					emitter:Clear()
				end
			end
			child:Destroy()
		end
	end
end

-- Replaces the character's cosmetics with `equipped` (category -> cosmetic id).
function CosmeticEffects.apply(character: Model, equipped: { [string]: string })
	CosmeticEffects.clear(character)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not (root and root:IsA("BasePart")) then
		return
	end
	for category, id in equipped do
		local def = Cosmetics.byId[id]
		if def and def.category == category then
			if def.trail then
				addTrail(root, def.trail)
			elseif def.aura then
				addAura(root, def.aura)
			end
		end
	end
end

return CosmeticEffects
