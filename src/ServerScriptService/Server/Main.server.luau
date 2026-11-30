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
	"CosmeticService",
	"RebirthService",
	"EventService",
	"SettingsService",
	"QuestService",
	"SyncService",
	"LeaderboardService",
	"AdminService",
}

-- Each service starts inside pcall, so one that errors doesn't stop the ones after it.
local failed = {}
for _, name in order do
	local ok, err = pcall(function()
		local service = require(Services:WaitForChild(name)) :: Service
		service.start()
	end)
	if not ok then
		table.insert(failed, name)
		warn(`[Main] {name} failed to start: {err}`)
	end
end

if #failed == 0 then
	print(`Brainrot Spinner server started ({#order} services)`)
else
	warn(
		`Brainrot Spinner server started with {#failed} failed service(s): {table.concat(
			failed,
			", "
		)}`
	)
end
