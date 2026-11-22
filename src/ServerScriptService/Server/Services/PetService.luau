--!strict
-- Sells pets and equips one at a time. The equipped pet is shown to everyone through the
-- player's "Pet" attribute (clients draw it following the player) and boosts cash or luck.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Pets = require(ReplicatedStorage.Shared.Config.Pets)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Notify = require(script.Parent.Parent.Util.Notify)
local RateLimit = require(script.Parent.Parent.Util.RateLimit)
local BrainrotService = require(script.Parent.BrainrotService)
local CashService = require(script.Parent.CashService)
local DataService = require(script.Parent.DataService)

local PetService = {}

local canAct = RateLimit.new(Settings.RequestCooldown)

local function showPet(player: Player)
	local data = DataService.get(player)
	player:SetAttribute("Pet", if data then data.equippedPet else nil)
end

local function equip(player: Player, petId: string?)
	local data = DataService.get(player)
	if not data then
		return
	end
	data.equippedPet = petId
	DataService.markChanged(player)
	BrainrotService.render(player) -- income labels on the base include the pet's boost
	showPet(player)
end

local function onBuy(player: Player, petId: unknown)
	if typeof(petId) ~= "string" or not canAct(player) then
		return
	end
	local def = Pets.byId[petId]
	local data = DataService.get(player)
	if not def or not data or data.pets[def.id] then
		return
	end
	if not CashService.trySpend(player, def.price) then
		Notify.send(player, `You need {Format.money(def.price)} for {def.displayName}.`, "error")
		return
	end
	data.pets[def.id] = true
	equip(player, def.id)
	Notify.send(player, `{def.displayName} joined you!`, "purchase")
end

-- An empty string unequips.
local function onEquip(player: Player, petId: unknown)
	if typeof(petId) ~= "string" or not canAct(player) then
		return
	end
	local data = DataService.get(player)
	if not data then
		return
	end
	if petId == "" then
		equip(player, nil)
	elseif data.pets[petId] then
		equip(player, petId)
	end
end

function PetService.start()
	Net.event("BuyPet").OnServerEvent:Connect(onBuy)
	Net.event("EquipPet").OnServerEvent:Connect(onEquip)
	DataService.profileLoaded:Connect(showPet)
	for _, player in Players:GetPlayers() do
		showPet(player)
	end
end

return PetService
