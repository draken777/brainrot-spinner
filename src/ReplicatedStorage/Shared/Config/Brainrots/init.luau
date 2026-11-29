--!strict
-- Every brainrot in the game, one file per rarity. Adding one = adding one entry to that file.
-- Within a rarity, prices and income climb, and income always grows with price.
local Rarities = require(script.Parent.Rarities)

export type Shape = "Ball" | "Block" | "Cylinder"

export type PartLook = { shape: Shape, size: Vector3, color: Color3, material: Enum.Material? }

-- How the model is assembled; see Shared/Models/BrainrotModel. Everything but body is optional.
export type Look = {
	body: PartLook,
	head: PartLook?,
	neck: number?, -- lifts the head on a neck this many studs long
	legs: { count: number, length: number, color: Color3, shoes: Color3? }?,
	ears: { color: Color3, long: boolean? }?,
	snout: { color: Color3, length: number }?,
	tail: Color3?,
	wings: Color3?,
	fin: Color3?,
	stripes: Color3?,
	props: { [string]: Color3 | boolean }?, -- prop name -> custom color, or true for its default
}

export type BrainrotEntry = {
	id: string,
	displayName: string,
	price: number,
	incomePerSecond: number,
	look: Look?, -- every brainrot but fused ones
	-- Optional card picture, an uploaded image like "rbxassetid://123". Cards show the 3D model
	-- when it's missing.
	image: string?,
	fusionOf: { string }?, -- fused (Divine) brainrots: the two brainrots it is made of
	rebirth: number?, -- fused brainrots: the rebirth that opens them
	color: Color3?, -- fused brainrots: their icon color
}

export type BrainrotDef = {
	id: string,
	displayName: string,
	price: number,
	incomePerSecond: number,
	look: Look, -- a fused brainrot gets its first half's look (only used when it has no model)
	image: string?,
	fusionOf: { string }?,
	rebirth: number?,
	rarity: Rarities.Rarity,
	color: Color3, -- main body color, for icons
}

-- Divine last: its fused brainrots refer to the ones before.
local RARITY_FILES: { Rarities.Rarity } =
	{ "Common", "Rare", "Epic", "Legendary", "Mythic", "Secret", "Divine" }

local list: { BrainrotDef } = {}
local byId: { [string]: BrainrotDef } = {}

for _, rarity in RARITY_FILES do
	local entries = require(script:WaitForChild(rarity)) :: { BrainrotEntry }
	for _, entry in entries do
		assert(byId[entry.id] == nil, `Duplicate brainrot id {entry.id}`)
		local def = table.clone(entry) :: any
		def.rarity = rarity
		if entry.fusionOf then
			for _, part in entry.fusionOf do
				assert(byId[part], `Fused brainrot {entry.id} uses unknown brainrot {part}`)
			end
			def.look = byId[entry.fusionOf[1]].look
		end
		def.color = entry.color or def.look.body.color
		table.insert(list, def)
		byId[entry.id] = def
	end
end

return {
	list = list,
	byId = byId,
}
