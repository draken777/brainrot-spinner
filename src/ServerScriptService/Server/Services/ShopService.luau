--!strict
-- The market area at the end of the escalators: builds the stalls, sells dice, and handles the
-- Shop, Base and Fusion teleport buttons. The server checks every purchase.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Dice = require(ReplicatedStorage.Shared.Config.Dice)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Notify = require(script.Parent.Parent.Util.Notify)
local RateLimit = require(script.Parent.Parent.Util.RateLimit)
local EscalatorBuilder = require(script.Parent.Parent.World.EscalatorBuilder)
local Layout = require(script.Parent.Parent.World.Layout)
local MarketBuilder = require(script.Parent.Parent.World.MarketBuilder)
local CashService = require(script.Parent.CashService)
local DataService = require(script.Parent.DataService)
local DiceService = require(script.Parent.DiceService)
local PlotService = require(script.Parent.PlotService)

local ShopService = {}

local canBuy = RateLimit.new(Settings.RequestCooldown)
local canTeleport = RateLimit.new(Settings.TeleportCooldown)
local market: MarketBuilder.Market

local function onBuyDice(player: Player, diceId: unknown, amount: unknown)
	-- amount must be one of the Dice Shop's choices (missing = 1, for old clients).
	local count = if amount == nil then 1 else amount
	if
		typeof(diceId) ~= "string"
		or typeof(count) ~= "number"
		or not table.find(Settings.DiceBuyAmounts, count)
		or not canBuy(player)
	then
		return
	end
	local def = Dice.byId[diceId]
	local data = DataService.get(player)
	if not def or not data then
		return
	end
	if def.rebirth and data.rebirths < def.rebirth then
		Notify.send(player, `The {def.displayName} opens at Rebirth {def.rebirth}.`, "error")
		return
	end
	local price = def.price * count
	local what = if count == 1 then `a {def.displayName}` else `{count} {def.displayName}` -- names end in "Dice", already plural
	if not CashService.trySpend(player, price) then
		Notify.send(player, `You need {Format.money(price)} for {what}.`, "error")
		return
	end
	DiceService.give(player, def.id, count)
	Notify.send(player, `Bought {what}! Hold one and click to roll.`, "purchase")
end

local function onTeleport(player: Player, destination: unknown)
	if
		(destination ~= "shop" and destination ~= "base" and destination ~= "fusion")
		or not canTeleport(player)
	then
		return
	end
	local character = player.Character
	if not character or not character:FindFirstChild("HumanoidRootPart") then
		return
	end
	if destination == "shop" then
		character:PivotTo(market.arrival)
	elseif destination == "fusion" then
		character:PivotTo(Layout.FusionArrival)
	else
		PlotService.sendHome(player)
	end
end

function ShopService.start()
	market = MarketBuilder.build(workspace)
	-- For the client's new-player guide, which points the way here.
	ReplicatedStorage:SetAttribute(
		"DiceShopPosition",
		market.arrival.Position - Vector3.new(0, 4, 0)
	)
	EscalatorBuilder.build(workspace)
	local spawnLocation = workspace:FindFirstChildOfClass("SpawnLocation")
	if spawnLocation then
		-- Still where players appear, but invisible: no grey pad or star decal.
		spawnLocation.Position = Layout.LobbySpawnPosition
		spawnLocation.Transparency = 1
		spawnLocation.CanCollide = false
		for _, child in spawnLocation:GetChildren() do
			if child:IsA("Decal") or child:IsA("Texture") then
				child:Destroy()
			end
		end
	end

	Net.event("BuyDice").OnServerEvent:Connect(onBuyDice)
	Net.event("Teleport").OnServerEvent:Connect(onTeleport)
end

return ShopService
