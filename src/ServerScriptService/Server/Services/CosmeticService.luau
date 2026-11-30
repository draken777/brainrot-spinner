--!strict
-- Sells gem cosmetics (Config/Cosmetics) and equips one per category. Looks only: nothing here
-- touches cash, luck, speed, rolls, odds or game passes. The server builds the effects on the
-- character (World/CosmeticEffects), so everyone sees them, and rebuilds them on every respawn.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cosmetics = require(ReplicatedStorage.Shared.Config.Cosmetics)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Notify = require(script.Parent.Parent.Util.Notify)
local RateLimit = require(script.Parent.Parent.Util.RateLimit)
local CosmeticEffects = require(script.Parent.Parent.World.CosmeticEffects)
local DataService = require(script.Parent.DataService)

local CosmeticService = {}

local canAct = RateLimit.new(Settings.RequestCooldown)

local function showLooks(player: Player)
	local data = DataService.get(player)
	local character = player.Character
	if data and character then
		CosmeticEffects.apply(character, data.cosmetics.equipped)
	end
end

local function equip(player: Player, category: Cosmetics.Category, id: string?)
	local data = DataService.get(player)
	if not data then
		return
	end
	data.cosmetics.equipped[category] = id
	DataService.markChanged(player)
	showLooks(player)
end

local function onBuy(player: Player, id: unknown)
	if typeof(id) ~= "string" or not canAct(player) then
		return
	end
	local def = Cosmetics.byId[id]
	local data = DataService.get(player)
	if not def or not data or data.cosmetics.owned[def.id] then
		return
	end
	if data.gems < def.gemPrice then
		Notify.send(
			player,
			`You need {Format.formatNumber(def.gemPrice)} gems for {def.displayName}. Unlock new brainrots in the Index to get gems!`,
			"error"
		)
		return
	end
	data.gems -= def.gemPrice
	data.cosmetics.owned[def.id] = true
	equip(player, def.category, def.id) -- also saves and syncs the gems and ownership
	Notify.send(player, `You got {def.displayName}!`, "purchase")
end

-- id nil unequips that category.
local function onEquip(player: Player, category: unknown, id: unknown)
	if
		typeof(category) ~= "string"
		or not table.find(Cosmetics.CATEGORIES, category :: any)
		or (id ~= nil and typeof(id) ~= "string")
		or not canAct(player)
	then
		return
	end
	local data = DataService.get(player)
	if not data then
		return
	end
	local slot = category :: Cosmetics.Category
	if id == nil then
		equip(player, slot, nil)
		return
	end
	local def = Cosmetics.byId[id :: string]
	if def and def.category == slot and data.cosmetics.owned[def.id] then
		equip(player, slot, def.id)
	end
end

local function watch(player: Player)
	player.CharacterAdded:Connect(function(character: Model)
		if not character:WaitForChild("HumanoidRootPart", 5) then
			return
		end
		local humanoid = character:FindFirstChildOfClass("Humanoid")
		if humanoid then
			-- Off as soon as they die; the old character (and all of it) is destroyed on respawn.
			humanoid.Died:Once(function()
				CosmeticEffects.clear(character)
			end)
		end
		if player.Character == character then
			showLooks(player)
		end
	end)
end

function CosmeticService.start()
	Net.event("BuyCosmetic").OnServerEvent:Connect(onBuy)
	Net.event("EquipCosmetic").OnServerEvent:Connect(onEquip)
	Players.PlayerAdded:Connect(watch)
	for _, player in Players:GetPlayers() do
		watch(player)
		showLooks(player)
	end
	DataService.profileLoaded:Connect(showLooks)
end

return CosmeticService
