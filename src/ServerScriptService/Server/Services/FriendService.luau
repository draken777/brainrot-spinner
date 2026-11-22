--!strict
-- Friend Boost: each player earns more for every Roblox friend in the same server (see
-- Economy.friendBonus). Recounted whenever someone joins or leaves; stored in data.friends,
-- which isn't saved.
local Players = game:GetService("Players")

local DataService = require(script.Parent.DataService)

local FriendService = {}

-- "smallerId:biggerId" -> whether those two are friends, so each pair is asked once.
local cache: { [string]: boolean } = {}

local function areFriends(a: Player, b: Player): boolean
	local low, high = math.min(a.UserId, b.UserId), math.max(a.UserId, b.UserId)
	local key = `{low}:{high}`
	if cache[key] == nil then
		local ok, result = pcall(a.IsFriendsWith, a, b.UserId)
		if not ok then
			return false -- try again next recount
		end
		cache[key] = result
	end
	return cache[key]
end

local function recount()
	local players = Players:GetPlayers()
	for _, player in players do
		local data = DataService.get(player)
		if data then
			local count = 0
			for _, other in players do
				if other ~= player and areFriends(player, other) then
					count += 1
				end
			end
			if data.friends ~= count then
				data.friends = count
				DataService.markChanged(player)
			end
		end
	end
end

function FriendService.start()
	DataService.profileLoaded:Connect(function()
		task.spawn(recount)
	end)
	Players.PlayerRemoving:Connect(function()
		task.defer(recount)
	end)
end

return FriendService
