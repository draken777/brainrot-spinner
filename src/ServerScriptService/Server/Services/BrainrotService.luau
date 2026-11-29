--!strict
-- The player's brainrots: the inventory, the ones placed on the base's pedestals, and moving them
-- between the two (hold one from the inventory, then use the pedestal's Place prompt). Also
-- granting new ones (with their one-time Index gems), selling, and Place Best.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Brainrots = require(ReplicatedStorage.Shared.Config.Brainrots)
local BrainrotModel = require(ReplicatedStorage.Shared.Models.BrainrotModel)
local Economy = require(ReplicatedStorage.Shared.Economy)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Rarities = require(ReplicatedStorage.Shared.Config.Rarities)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Variants = require(ReplicatedStorage.Shared.Config.Variants)
local QuestProgress = require(script.Parent.Parent.Data.QuestProgress)
local Notify = require(script.Parent.Parent.Util.Notify)
local RateLimit = require(script.Parent.Parent.Util.RateLimit)
local UnitTool = require(script.Parent.Parent.World.UnitTool)
local HotbarTools = require(script.Parent.Parent.World.HotbarTools)
local CashService = require(script.Parent.CashService)
local DataService = require(script.Parent.DataService)
local PlotService = require(script.Parent.PlotService)

local BrainrotService = {}

-- What render() has put on each pedestal, so later renders only touch the pedestals that changed
-- (rebuilding everything made the whole base blink).
type SlotView = {
	key: string?,
	model: Model?,
	incomeLabel: TextLabel?,
	placePrompt: ProximityPrompt?,
}
type Rendered = { folder: Folder, slots: { [number]: SlotView } }
local rendered: { [Player]: Rendered } = {}
local canAct = RateLimit.new(Settings.RequestCooldown)
local canSellAll = RateLimit.new(1)
-- No new hotbar Tools until this os.clock(), so a roll's result doesn't show before its reveal.
local hotbarHeldUntil: { [Player]: number } = {}

-- "Gold Tung Tung Tung Sahur", or just the name for a Normal one.
function BrainrotService.unitName(key: string): string
	local def, variant = Economy.unit(key)
	local name = if def then def.displayName else key
	return if variant.id == Variants.NORMAL then name else `{variant.displayName} {name}`
end

local function heldTool(player: Player): Tool?
	local character = player.Character
	local tool = character and character:FindFirstChildOfClass("Tool")
	return if tool and tool:GetAttribute("UnitKey") then tool else nil
end

local function refillTools(player: Player)
	local data = DataService.get(player)
	if data then
		HotbarTools.sync(player, data.inventory)
		if os.clock() >= (hotbarHeldUntil[player] or 0) then
			HotbarTools.refill(player, data.inventory, BrainrotService.unitName)
		end
	end
end

local function changed(player: Player)
	DataService.markChanged(player)
	BrainrotService.render(player)
end
BrainrotService.changed = changed

-- Puts the held brainrot on an empty pedestal.
local function place(player: Player, slot: number)
	local data = DataService.get(player)
	local tool = heldTool(player)
	if
		not data
		or not tool
		or data.placed[tostring(slot)]
		or slot > Economy.slotCount(data)
		or not canAct(player)
	then
		return
	end
	local key = tool:GetAttribute("UnitKey") :: string
	local index = table.find(data.inventory, key)
	tool:Destroy()
	if not index then
		Notify.send(player, "That brainrot isn't in your inventory anymore.", "error")
		return
	end
	table.remove(data.inventory, index)
	data.placed[tostring(slot)] = key
	QuestProgress.add(data, "placed", 1)
	changed(player)
end

-- Moves a placed brainrot back into the inventory.
local function pickUp(player: Player, slot: number)
	local data = DataService.get(player)
	local key = data and data.placed[tostring(slot)]
	if not data or not key or not canAct(player) then
		return
	end
	if #data.inventory >= Settings.InventoryLimit then
		Notify.send(player, "Your inventory is full! Sell some brainrots first.", "error")
		return
	end
	data.placed[tostring(slot)] = nil
	table.insert(data.inventory, key)
	changed(player)
end

local function prompt(
	parent: Instance,
	player: Player,
	action: string,
	object: string,
	onTrigger: () -> ()
): ProximityPrompt
	local newPrompt = Instance.new("ProximityPrompt")
	newPrompt.ActionText = action
	newPrompt.ObjectText = object
	newPrompt.HoldDuration = 0.3
	newPrompt.MaxActivationDistance = 12
	newPrompt.RequiresLineOfSight = false
	-- Clients hide prompts that aren't theirs; the owner check below is the real guard.
	newPrompt:SetAttribute("OwnerUserId", player.UserId)
	newPrompt.Triggered:Connect(function(who: Player)
		if who == player then
			onTrigger()
		end
	end)
	newPrompt.Parent = parent
	return newPrompt
end

local function clearSlot(view: SlotView?)
	if view then
		if view.model then
			view.model:Destroy()
		end
		if view.placePrompt then
			view.placePrompt:Destroy()
		end
	end
end

local function clear(player: Player)
	local old = rendered[player]
	rendered[player] = nil
	if old then
		old.folder:Destroy()
		for _, view in old.slots do
			clearSlot(view)
		end
	end
end

local function buildModel(
	player: Player,
	slot: BasePart,
	index: number,
	key: string,
	incomeText: string,
	folder: Folder
): SlotView
	local def, variant = Economy.unit(key)
	local model = BrainrotModel.build(def :: Brainrots.BrainrotDef, incomeText, variant)
	model:PivotTo(slot.CFrame * CFrame.new(0, slot.Size.Y / 2, 0))
	-- Clients bob the model around this resting spot. Atomic streaming sends the whole model
	-- at once, so its parts never arrive apart.
	local rest = model:GetPivot()
	model:SetAttribute("RestPivot", rest)
	-- Each part's spot relative to the rest pivot, so clients never have to read it back
	-- from a part they may already have moved.
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			descendant:SetAttribute("RestOffset", rest:ToObjectSpace(descendant.CFrame))
		end
	end
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	prompt(
		model.PrimaryPart :: BasePart,
		player,
		"Pick up",
		BrainrotService.unitName(key),
		function()
			pickUp(player, index)
		end
	)
	model.Parent = folder
	-- The name/income sign's income line, so a new multiplier only changes its text.
	local incomeLabel: TextLabel? = nil
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("TextLabel") and descendant.Text == incomeText then
			incomeLabel = descendant
		end
	end
	return { key = key, model = model, incomeLabel = incomeLabel }
end

-- Brings the player's pedestals in line with their data: each pedestal shows its brainrot, an
-- empty open one gets a Place prompt, and locked ones stay bare. Only pedestals that changed are
-- rebuilt.
function BrainrotService.render(player: Player)
	local plot = PlotService.getPlot(player)
	local data = DataService.get(player)
	if not plot or not data then
		return
	end
	refillTools(player)
	local unlocked = Economy.slotCount(data)
	PlotService.refreshSlots(player, unlocked)
	-- Brainrots on pedestals that aren't open (e.g. from before slots came with rebirths) go back
	-- to the inventory.
	for slot, key in data.placed do
		if (tonumber(slot) or 0) > unlocked then
			data.placed[slot] = nil
			table.insert(data.inventory, key)
			DataService.markChanged(player)
		end
	end

	local view = rendered[player]
	if not view or view.folder.Parent ~= plot.model then
		clear(player)
		local folder = Instance.new("Folder")
		folder.Name = "Brainrots"
		folder.Parent = plot.model
		view = { folder = folder, slots = {} }
		rendered[player] = view
	end
	local current = view :: Rendered

	local multiplier = Economy.incomeMultiplier(data)
	for i, slot in plot.slots do
		local key = data.placed[tostring(i)]
		local old = current.slots[i]
		if key and Economy.unit(key) then
			local incomeText = `+{Format.money(Economy.unitIncome(key) * multiplier)}/s`
			if old and old.key == key and old.model then
				if old.incomeLabel then
					old.incomeLabel.Text = incomeText
				end
			else
				clearSlot(old)
				current.slots[i] = buildModel(player, slot, i, key, incomeText, current.folder)
			end
		elseif i <= unlocked then
			if not (old and old.placePrompt) then
				clearSlot(old)
				-- Clients only show this while the owner is holding a brainrot.
				local placePrompt = prompt(slot, player, "Place here", "Empty pedestal", function()
					place(player, i)
				end)
				placePrompt:SetAttribute("PlacePrompt", true)
				current.slots[i] = { placePrompt = placePrompt }
			end
		else
			clearSlot(old)
			current.slots[i] = nil
		end
	end
end

-- Adds a brainrot (Normal unless a variant is given) to the inventory. A first-ever unit pays its
-- Index gems; the "New in your Index" message waits `revealDelay` seconds so it doesn't spoil a
-- roll animation. Returns the unit key and whether Auto Sell sold it right away, or nil if the
-- inventory is full.
function BrainrotService.grant(
	player: Player,
	id: string,
	variant: string?,
	revealDelay: number?
): (string?, boolean)
	local data = DataService.get(player)
	local variantId = variant or Variants.NORMAL
	local def = Brainrots.byId[id]
	if
		not data
		or not def
		or not Variants.byId[variantId]
		or #data.inventory >= Settings.InventoryLimit
	then
		return nil, false
	end
	local key = Variants.key(id, variantId)
	local isNew = not data.ownedEver[key]
	if isNew then
		data.ownedEver[key] = true
		local gems = Economy.gemsFor(key)
		data.gems += gems
		task.delay(
			revealDelay or 0,
			Notify.send,
			player,
			`New in your Index: {BrainrotService.unitName(key)}! +{gems} gems`,
			"reward"
		)
	end

	-- Auto Sell: plain duplicates at or below the chosen rarity turn straight into cash.
	local threshold = Rarities[data.settings.autoSell :: any]
	if
		not isNew
		and threshold
		and variantId == Variants.NORMAL
		and Rarities[def.rarity].order <= threshold.order
	then
		CashService.earn(player, Economy.sellPrice(key))
		DataService.markChanged(player)
		return key, true
	end
	table.insert(data.inventory, key)
	DataService.markChanged(player)
	-- It joins the hotbar once the roll animation has shown it.
	local heldUntil = os.clock() + (revealDelay or 0)
	hotbarHeldUntil[player] = heldUntil
	task.delay(revealDelay or 0, function()
		if hotbarHeldUntil[player] == heldUntil then -- no newer roll is still being revealed
			hotbarHeldUntil[player] = nil
			refillTools(player)
		end
	end)
	return key, false
end

-- Puts the highest earners on the pedestals and everything else in the inventory.
local function placeBest(player: Player)
	local data = DataService.get(player)
	if not data or not canAct(player) then
		return
	end
	local all = table.clone(data.inventory)
	for _, key in data.placed do
		table.insert(all, key)
	end
	table.sort(all, function(a, b)
		return Economy.unitIncome(a) > Economy.unitIncome(b)
	end)
	local slots = Economy.slotCount(data)
	local placedBefore = #all - #data.inventory
	data.placed = {}
	data.inventory = {}
	for i, key in all do
		if i <= slots then
			data.placed[tostring(i)] = key
		else
			table.insert(data.inventory, key)
		end
	end
	-- Only brainrots that went from the inventory onto a pedestal count for the quest.
	local newlyPlaced = math.min(#all, slots) - placedBefore
	if newlyPlaced > 0 then
		QuestProgress.add(data, "placed", newlyPlaced)
	end
	HotbarTools.dropAll(player)
	changed(player)
end

-- From the Inventory menu: where ("inventory" or "slot"), the index there, and the key the
-- player saw, so a stale click can't sell whatever has since moved into that spot.
local function sell(player: Player, where: unknown, index: unknown, key: unknown)
	local data = DataService.get(player)
	if
		not data
		or typeof(index) ~= "number"
		or index ~= index // 1
		or typeof(key) ~= "string"
		or not canAct(player)
	then
		return
	end
	if where == "inventory" and data.inventory[index] == key then
		table.remove(data.inventory, index)
	elseif where == "slot" and data.placed[tostring(index)] == key then
		data.placed[tostring(index)] = nil
	else
		return
	end
	local refund = Economy.sellPrice(key)
	CashService.earn(player, refund)
	changed(player)
	Notify.send(
		player,
		`Sold {BrainrotService.unitName(key)} for {Format.money(refund)}`,
		"success"
	)
end

-- Sells everything in the inventory (not what's on the base).
local function sellAll(player: Player)
	local data = DataService.get(player)
	if not data or #data.inventory == 0 or not canSellAll(player) then
		return
	end
	local refund, count = 0, #data.inventory
	for _, key in data.inventory do
		refund += Economy.sellPrice(key)
	end
	data.inventory = {}
	HotbarTools.dropAll(player)
	CashService.earn(player, refund)
	changed(player)
	Notify.send(player, `Sold {count} brainrots for {Format.money(refund)}`, "success")
end

-- Gives the player a Tool of one inventory brainrot to carry to a pedestal.
local function hold(player: Player, index: unknown, key: unknown)
	local data = DataService.get(player)
	local backpack = player:FindFirstChildOfClass("Backpack")
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if
		not data
		or not backpack
		or not humanoid
		or typeof(index) ~= "number"
		or typeof(key) ~= "string"
	then
		return
	end
	if data.inventory[index] ~= key or not canAct(player) then
		return
	end
	-- Already in the hotbar: just take it out.
	for _, child in backpack:GetChildren() do
		if child:IsA("Tool") and child:GetAttribute("UnitKey") == key then
			humanoid:EquipTool(child)
			return
		end
	end
	local tool = UnitTool.build(key, BrainrotService.unitName(key))
	if tool then
		tool.Parent = backpack
		humanoid:EquipTool(tool)
	end
end

-- Empties the base and inventory, for rebirths.
function BrainrotService.clearAll(player: Player)
	local data = DataService.get(player)
	if data then
		data.placed = {}
		data.inventory = {}
		HotbarTools.dropAll(player)
		changed(player)
	end
end

function BrainrotService.start()
	Net.event("SellAll").OnServerEvent:Connect(sellAll)
	Net.event("SellUnit").OnServerEvent:Connect(sell)
	Net.event("HoldUnit").OnServerEvent:Connect(hold)
	Net.event("PlaceBest").OnServerEvent:Connect(placeBest)
	DataService.profileLoaded:Connect(BrainrotService.render)
	PlotService.plotAssigned:Connect(BrainrotService.render)
	local function watch(player: Player)
		player.CharacterAdded:Connect(function()
			-- The backpack is new on each spawn; let DiceService put the dice in first.
			task.wait(1)
			refillTools(player)
		end)
	end
	Players.PlayerAdded:Connect(watch)
	for _, player in Players:GetPlayers() do
		watch(player)
	end
	Players.PlayerRemoving:Connect(function(player: Player)
		clear(player)
		hotbarHeldUntil[player] = nil
	end)
end

return BrainrotService
