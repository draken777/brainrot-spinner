--!strict
-- Fusion menu (opened at the Fusion Machine). First the character fusions: two brainrots plus a
-- fee make a fused Divine brainrot, for each one the player's rebirths have opened (and the next
-- one, locked). Then one row per brainrot + mutation the player owns, counting the inventory and
-- pedestals, with what 2 of them fuse into. Ready rows come first.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Brainrots = require(ReplicatedStorage.Shared.Config.Brainrots)
local Economy = require(ReplicatedStorage.Shared.Economy)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)
local State = require(script.Parent.Parent.State)
local BrainrotCard = require(script.Parent.Parent.Ui.BrainrotCard)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local label = Components.label

local FusionController = {}

local ROW_HEIGHT = 96
local fuse = Net.event("Fuse")
local fuseRecipe = Net.event("FuseRecipe")

local content: ScrollingFrame
local header: TextLabel
local lastKey = ""

-- Income per second with the player's multipliers, the same number the base shows.
local function boosted(perSecond: number): number
	return perSecond * (if State.data then Economy.incomeMultiplier(State.data) else 1)
end

local function unitName(key: string): string
	local def, variant = Economy.unit(key)
	local name = if def then def.displayName else key
	return if variant.id == Variants.NORMAL then name else `{variant.displayName} {name}`
end

-- How many of each unit key the player owns, on pedestals and in the inventory.
local function counts(): { [string]: number }
	local result: { [string]: number } = {}
	local data = State.data
	if data then
		for _, key in data.inventory do
			result[key] = (result[key] or 0) + 1
		end
		for _, key in data.placed do
			result[key] = (result[key] or 0) + 1
		end
	end
	return result
end

local function buildRow(key: string, count: number, order: number)
	local def, variant = Economy.unit(key)
	if not def then
		return
	end
	local id = Variants.parse(key)
	local nextVariant = Variants.nextOf(variant.id)
	local resultKey = if nextVariant then Variants.key(id, nextVariant) else nil
	local ready = resultKey ~= nil and count >= Settings.FusionCount

	local card = Components.card(content, order, ROW_HEIGHT)
	BrainrotCard.create(
		def,
		card,
		UDim2.fromOffset(0, 0),
		UDim2.fromOffset(70, ROW_HEIGHT - 8),
		false,
		variant
	)
	label({
		Position = UDim2.fromOffset(80, 0),
		Size = UDim2.new(0.62, -80, 0.36, 0),
		Text = unitName(key),
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = 20,
		Parent = card,
	})
	label({
		Position = UDim2.new(0, 80, 0.36, 0),
		Size = UDim2.new(0.62, -80, 0.28, 0),
		Text = `You have {count}/{Settings.FusionCount}`,
		TextColor3 = if ready then Theme.Green else Theme.Muted,
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = 16,
		Parent = card,
	})
	label({
		Position = UDim2.new(0, 80, 0.64, 0),
		Size = UDim2.new(0.62, -80, 0.3, 0),
		Text = if resultKey
			then `→ {unitName(resultKey)}  {Format.money(boosted(Economy.unitIncome(resultKey)))}/s`
			else "Already the best mutation!",
		TextColor3 = if resultKey then Variants.byId[nextVariant :: string].color else Theme.Yellow,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextStrokeTransparency = 0.5,
		MaxTextSize = 16,
		Parent = card,
	})
	Components.button({
		Text = if ready
			then "Fuse!"
			elseif resultKey then `Need {Settings.FusionCount - count} more`
			else "Max",
		Color = if ready then Theme.Purple else Theme.Disabled,
		Size = UDim2.new(0.34, 0, 0.7, 0),
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.fromScale(1, 0.5),
		MaxTextSize = 20,
		Parent = card,
	}, function()
		if ready then
			fuse:FireServer(key)
		end
	end)
end

-- Brainrot ids the player owns at least one of, in any mutation.
local function ownedIds(owned: { [string]: number }): { [string]: boolean }
	local result = {}
	for key in owned do
		result[(Variants.parse(key))] = true
	end
	return result
end

-- Fused brainrots the player can make now, plus the next locked ones, by rebirth.
local function recipes(rebirths: number): { Brainrots.BrainrotDef }
	local result = {}
	local nextLocked = math.huge
	for _, def in Brainrots.list do
		if def.fusionOf and (def.rebirth or 0) > rebirths then
			nextLocked = math.min(nextLocked, def.rebirth or 0)
		end
	end
	for _, def in Brainrots.list do
		if def.fusionOf and (def.rebirth or 0) <= nextLocked then
			table.insert(result, def)
		end
	end
	table.sort(result, function(a, b)
		return a.incomePerSecond > b.incomePerSecond
	end)
	return result
end

local function buildRecipeRow(
	def: Brainrots.BrainrotDef,
	have: { [string]: boolean },
	rebirths: number,
	order: number
)
	local halves = def.fusionOf :: { string }
	local locked = (def.rebirth or 0) > rebirths
	local ready = not locked and have[halves[1]] == true and have[halves[2]] == true
	local card = Components.card(content, order, ROW_HEIGHT)
	BrainrotCard.create(
		def,
		card,
		UDim2.fromOffset(0, 0),
		UDim2.fromOffset(70, ROW_HEIGHT - 8),
		locked
	)
	label({
		Position = UDim2.fromOffset(80, 0),
		Size = UDim2.new(0.62, -80, 0.36, 0),
		Text = `{def.displayName}  {Format.money(boosted(def.incomePerSecond))}/s`,
		TextColor3 = Theme.Yellow,
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = 20,
		Parent = card,
	})
	-- Halves the player has are green, missing ones red.
	local parts = {}
	for _, half in halves do
		local color = if have[half] then Theme.Green else Theme.Red
		table.insert(
			parts,
			`<font color="#{color:ToHex()}">{Brainrots.byId[half].displayName}</font>`
		)
	end
	label({
		Position = UDim2.new(0, 80, 0.36, 0),
		Size = UDim2.new(0.62, -80, 0.28, 0),
		RichText = true,
		Text = table.concat(parts, "  +  "),
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = 16,
		Parent = card,
	})
	label({
		Position = UDim2.new(0, 80, 0.64, 0),
		Size = UDim2.new(0.62, -80, 0.3, 0),
		Text = `Fee: {Format.money(def.price * Settings.FusionRecipeFee)}`,
		TextColor3 = Theme.Cash,
		TextXAlignment = Enum.TextXAlignment.Left,
		MaxTextSize = 16,
		Parent = card,
	})
	Components.button({
		Text = if locked then `Rebirth {def.rebirth}` elseif ready then "Fuse!" else "Need both",
		Color = if ready then Theme.Purple else Theme.Disabled,
		Size = UDim2.new(0.34, 0, 0.7, 0),
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.fromScale(1, 0.5),
		MaxTextSize = 20,
		Parent = card,
	}, function()
		if ready then
			fuseRecipe:FireServer(def.id)
		end
	end)
end

local function rebuild()
	local owned = counts()
	-- Rows are rebuilt only when what the player owns changes.
	local parts = {}
	for key, count in owned do
		table.insert(parts, `{key}={count}`)
	end
	table.sort(parts)
	local rebirths = if State.data then State.data.rebirths else 0
	local signature = `{rebirths};` .. table.concat(parts, ",")
	if signature == lastKey then
		return
	end
	lastKey = signature

	for _, child in content:GetChildren() do
		if child:IsA("Frame") then
			child:Destroy()
		end
	end
	local keys = {}
	for key in owned do
		table.insert(keys, key)
	end
	-- Ready to fuse first, then the best earners.
	local function score(key: string): number
		local _, variant = Economy.unit(key)
		local ready = owned[key] >= Settings.FusionCount and Variants.nextOf(variant.id) ~= nil
		return (if ready then 1e300 else 0) + Economy.unitIncome(key)
	end
	table.sort(keys, function(a, b)
		return score(a) > score(b)
	end)
	local have = ownedIds(owned)
	local fusions = recipes(rebirths)
	for i, def in fusions do
		buildRecipeRow(def, have, rebirths, i + 1)
	end
	for i, key in keys do
		buildRow(key, owned[key], #fusions + i + 1)
	end
	header.Text = if #keys == 0
		then "You have no brainrots yet. Roll some dice first!"
		else `Fuse two brainrots into a Divine one (top). Or put in {Settings.FusionCount} of the same brainrot for the next mutation:\nNormal → Gold → Emerald → Ruby → Diamond → Galaxy → Rainbow`
end

function FusionController.start()
	content = UIController.addPanel("Fusion", "Fusion Machine", Theme.Purple, function()
		lastKey = ""
		rebuild()
	end, false)
	header = label({
		LayoutOrder = 0,
		Size = UDim2.new(1, -8, 0, 60),
		Text = "",
		TextColor3 = Theme.Muted,
		TextWrapped = true,
		MaxTextSize = 17,
		Parent = content,
	})
	State.changed:Connect(function()
		if UIController.isOpen("Fusion") then
			rebuild()
		end
	end)
end

return FusionController
