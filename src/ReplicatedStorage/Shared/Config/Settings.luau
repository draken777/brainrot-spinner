--!strict
-- Tuning numbers. Change values here, not in service code.
return table.freeze({
	StartingCash = 600, -- enough for a first Wooden Dice
	InventoryLimit = 100, -- brainrots a player can keep off their base
	HotbarUnits = 8, -- inventory brainrots also shown in the hotbar, after the dice
	IncomeTickSeconds = 1,
	StartSlots = 5, -- pedestals open before any rebirth
	SlotsPerRebirth = 1, -- each rebirth opens this many more
	SlotsPerFloor = 10, -- 5 on each side; the next floor opens when a floor is full
	MaxSlots = 20, -- slots a plot can ever have (2 floors)
	AutosaveSeconds = 60,
	MaxPlayers = 8,
	PlotCount = 8,
	SellRefund = 0.5, -- share of the price you get back when selling
	FusionCount = 2, -- copies the Fusion Machine turns into one with the next mutation
	FusionRecipeFee = 20, -- character fusion costs this many times the fused brainrot's price
	RequestCooldown = 0.25, -- seconds between buy/sell requests per player
	DiceBuyAmounts = table.freeze({ 1, 10, 100 }), -- how many dice one click buys in the Dice Shop

	TeleportCooldown = 1,
	-- A player left with no brainrots, dice or cash gets a free starter dice, at most this often.
	-- (Without a limit, selling every roll right away gave endless free dice.)
	FreeDiceCooldown = 15 * 60,

	OfflineCapSeconds = 2 * 60 * 60,
	OfflineRate = 0.5, -- offline income is this share of normal income

	LeaderboardRefreshSeconds = 120,
	BaseWalkSpeed = 16,

	FriendBoostPerFriend = 0.1, -- +10% income for each Roblox friend in the server
	FriendBoostMaxFriends = 5,

	-- Trading
	TradeMaxUnits = 6, -- brainrots each side can offer
	TradeRequestSeconds = 20, -- how long a trade request waits for an answer
	TradeMaxDifference = 0.1, -- the two offers' income may differ by at most this share (10%)
})
