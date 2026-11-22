--!strict
-- Per-player cooldown for remote requests. Returns a function that says whether to allow a request.
local Players = game:GetService("Players")

export type Limiter = (player: Player) -> boolean

local function new(cooldown: number): Limiter
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player: Player)
		last[player] = nil
	end)

	return function(player: Player): boolean
		local now = os.clock()
		local previous = last[player]
		if previous and now - previous < cooldown then
			return false
		end
		last[player] = now
		return true
	end
end

return { new = new }
