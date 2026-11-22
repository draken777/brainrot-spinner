--!strict
local Services = script.Parent:WaitForChild("Services")

type Service = { start: () -> () }

-- Order matters: data first, everything else depends on it.
local order = {
	"DataService",
	"PlotService",
	"CashService",
	"BrainrotService",
	"TradeService",
	"DiceService",
	"CollectService",
	"FloorService",
	"FriendService",
	"GamePassService",
	"ShopService",
	"WorldService",
	"FusionService",
	"UpgradeService",
	"PotionService",
	"PetService",
	"RebirthService",
	"EventService",
	"SettingsService",
	"QuestService",
	"SyncService",
	"LeaderboardService",
	"AdminService",
}

for _, name in order do
	local service = require(Services:WaitForChild(name)) :: Service
	service.start()
end

print(`Brainrot Spinner server started ({#order} services)`)
