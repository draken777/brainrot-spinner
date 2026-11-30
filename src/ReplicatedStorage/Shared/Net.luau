--!strict
-- RemoteEvents, created by the server at runtime in ReplicatedStorage.Remotes.
-- Client -> server: Teleport, BuyDice, BuyPotion, BuyPet, EquipPet, SellUnit, SellAll, HoldUnit,
--   PlaceBest, BuyUpgrade, Rebirth, ClaimDaily, ClaimQuest, ClaimGift, SetSetting, Fuse,
--   TradeRespond, TradeAction, FuseRecipe, UsePotion, BuyCosmetic, EquipCosmetic
-- Server -> client: PlayerState, RollResult, Notify, Announce, TradeInvite, TradeUpdate
-- Dice are rolled by using the dice Tool, which the server handles directly.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local NAMES = {
	"Teleport",
	"BuyDice",
	"BuyPotion",
	"BuyPet",
	"EquipPet",
	"SellUnit",
	"SellAll",
	"HoldUnit",
	"PlaceBest",
	"BuyUpgrade",
	"Rebirth",
	"ClaimDaily",
	"ClaimQuest",
	"ClaimGift",
	"SetSetting",
	"Fuse",
	"PlayerState",
	"RollResult",
	"Notify",
	"Announce",
	"TradeRespond",
	"TradeAction",
	"TradeInvite",
	"TradeUpdate",
	"FuseRecipe",
	"UsePotion",
	"BuyCosmetic",
	"EquipCosmetic",
}

local isServer = RunService:IsServer()
local folder: Instance

if isServer then
	folder = ReplicatedStorage:FindFirstChild("Remotes") or Instance.new("Folder")
	folder.Name = "Remotes"
	for _, name in NAMES do
		if not folder:FindFirstChild(name) then
			local remote = Instance.new("RemoteEvent")
			remote.Name = name
			remote.Parent = folder
		end
	end
	folder.Parent = ReplicatedStorage
else
	folder = ReplicatedStorage:WaitForChild("Remotes")
end

local Net = {}

function Net.event(name: string): RemoteEvent
	local remote = if isServer then folder:FindFirstChild(name) else folder:WaitForChild(name)
	assert(remote and remote:IsA("RemoteEvent"), `Unknown remote {name}`)
	return remote
end

return Net
