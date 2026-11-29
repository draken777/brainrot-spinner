--!strict
-- Potions: bought at the Potions stall into the player's inventory (data.potions), then used from
-- the Inventory's Potions tab. Using one starts a timed boost, saved as the time it wears off, so it
-- keeps ticking down (and runs out) even while the player is offline. Using another of the same
-- potion adds time, up to a cap. Each potion has an hourly stock per player (Config/Potions). Only
-- one Luck and one Cash potion can run at a time: another strength of the same kind waits until
-- the active one ends.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Potions = require(ReplicatedStorage.Shared.Config.Potions)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Notify = require(script.Parent.Parent.Util.Notify)
local RateLimit = require(script.Parent.Parent.Util.RateLimit)
local BrainrotService = require(script.Parent.BrainrotService)
local CashService = require(script.Parent.CashService)
local DataService = require(script.Parent.DataService)

local PotionService = {}

local canBuy = RateLimit.new(Settings.RequestCooldown)
local canUse = RateLimit.new(Settings.RequestCooldown)

-- Puts potions in the player's inventory (also used by quest and gift prizes).
function PotionService.give(player: Player, potionId: string, amount: number)
	local data = DataService.get(player)
	if not data or not Potions.byId[potionId] then
		return
	end
	data.potions[potionId] = (data.potions[potionId] or 0) + amount
	DataService.markChanged(player)
end

local function onBuy(player: Player, potionId: unknown)
	if typeof(potionId) ~= "string" or not canBuy(player) then
		return
	end
	local def = Potions.byId[potionId]
	local data = DataService.get(player)
	if not def or not data then
		return
	end

	local window = Potions.stockWindow(os.time())
	if data.potionStock.window ~= window then
		data.potionStock = { window = window, bought = {} }
	end
	if (data.potionStock.bought[def.id] or 0) >= Potions.stockFor(def, window) then
		Notify.send(player, `{def.displayName} is sold out. New stock every hour.`, "error")
		return
	end
	if not CashService.trySpend(player, def.price) then
		Notify.send(player, `You need {Format.money(def.price)} for a {def.displayName}.`, "error")
		return
	end

	data.potionStock.bought[def.id] = (data.potionStock.bought[def.id] or 0) + 1
	PotionService.give(player, def.id, 1)
	Notify.send(player, `{def.displayName} added to your Inventory (Potions tab).`, "purchase")
end

local function onUse(player: Player, potionId: unknown)
	if typeof(potionId) ~= "string" or not canUse(player) then
		return
	end
	local def = Potions.byId[potionId]
	local data = DataService.get(player)
	if not def or not data or (data.potions[def.id] or 0) < 1 then
		return
	end

	local now = os.time()
	for _, other in Potions.list do
		if other.kind == def.kind and other.id ~= def.id and (data.boosts[other.id] or 0) > now then
			Notify.send(
				player,
				`{other.displayName} is still active. Wait for it to end first.`,
				"error"
			)
			return
		end
	end
	local current = math.max(now, data.boosts[def.id] or 0)
	if current - now + def.seconds > def.maxSeconds then
		Notify.send(
			player,
			`{def.displayName} is already at the {Format.duration(def.maxSeconds)} limit.`,
			"error"
		)
		return
	end

	data.potions[def.id] -= 1
	if data.potions[def.id] <= 0 then
		data.potions[def.id] = nil
	end
	data.boosts[def.id] = current + def.seconds
	DataService.markChanged(player)
	BrainrotService.render(player) -- income labels on the base include the boost
	Notify.send(
		player,
		`{def.displayName} active for {Format.duration(data.boosts[def.id] - now)}!`,
		"purchase"
	)
end

function PotionService.start()
	Net.event("BuyPotion").OnServerEvent:Connect(onBuy)
	Net.event("UsePotion").OnServerEvent:Connect(onUse)
end

return PotionService
