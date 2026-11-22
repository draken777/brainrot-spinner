--!strict
-- Sends a short toast message to one player's screen.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)

export type Kind = "info" | "success" | "error" | "purchase" | "reward"

local remote = Net.event("Notify")

local function send(player: Player, text: string, kind: Kind)
	remote:FireClient(player, text, kind)
end

return { send = send }
