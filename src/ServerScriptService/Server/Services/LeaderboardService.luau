--!strict
-- Global leaderboards next to the market (top cash earned, rebirths, Index count), each backed
-- by an OrderedDataStore and refreshed every few minutes. A player's scores are also written when
-- they leave, so the boards don't miss their last few minutes.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Format = require(ReplicatedStorage.Shared.Util.Format)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local DataTemplate = require(script.Parent.Parent.Data.DataTemplate)
local Layout = require(script.Parent.Parent.World.Layout)
local DataService = require(script.Parent.DataService)

local LeaderboardService = {}

type BoardDef = {
	store: string,
	title: string,
	color: Color3,
	value: (DataTemplate.PlayerData) -> number,
	format: (number) -> string,
	logScale: boolean?, -- store log10(value) so huge numbers fit (see encode)
}

local ROWS = 10
-- Players kept off the boards (the game's owner asked for these): by user id, and by username
-- for ones whose id isn't known. The game's creator is always left off too.
local HIDDEN_IDS: { [number]: boolean } = { [125870141] = true } -- DrakenG
local HIDDEN_NAMES: { [string]: boolean } = { drakeng = true, theshamil35 = true, ssorkun35 = true }
local EXTRA_ROWS = 5 -- read a few more, so hidden ones don't leave gaps
local BOARD_SPACING = 18 -- studs between board centers, side by side
local MAX_SCORE = 2 ^ 53 -- OrderedDataStore values must be whole numbers in range
-- Cash grows far past 2^53 (about $9Qa), so log-scale boards store log10(value + 1) times this.
-- log10 of the largest double is ~308, so scores stay under 2^53 with ~12 digits of precision.
local LOG_PRECISION = 1e12

local function encode(def: BoardDef, value: number): number
	if value ~= value or value <= 0 then
		return 0
	end
	if def.logScale then
		value = math.log10(math.min(value, 1e300) + 1) * LOG_PRECISION
	end
	return math.clamp(math.floor(value), 0, MAX_SCORE)
end

local function decode(def: BoardDef, score: number): number
	if def.logScale then
		return math.max(0, 10 ^ (score / LOG_PRECISION) - 1)
	end
	return score
end

local function indexCount(data: DataTemplate.PlayerData): number
	local count = 0
	for _ in data.ownedEver do
		count += 1
	end
	return count
end

local BOARDS: { BoardDef } = {
	-- "TopCash" held raw values capped at 2^53; V2 is log-scaled, so it starts as a new store.
	{
		store = "TopCashV2",
		title = "Top Earned",
		color = Color3.fromRGB(255, 210, 60),
		value = function(data)
			return data.totalEarned
		end,
		format = Format.money,
		logScale = true,
	},
	{
		store = "TopRebirths",
		title = "Top Rebirths",
		color = Color3.fromRGB(255, 90, 170),
		value = function(data)
			return data.rebirths
		end,
		format = tostring,
	},
	{
		store = "TopIndex",
		title = "Top Index",
		color = Color3.fromRGB(80, 220, 160),
		value = indexCount,
		format = tostring,
	},
}

local names: { [number]: string } = {}
local stores: { [BoardDef]: OrderedDataStore } = {}

local function nameFor(userId: number): string
	if names[userId] then
		return names[userId]
	end
	local ok, name = pcall(function()
		return Players:GetNameFromUserIdAsync(userId)
	end)
	names[userId] = if ok then name else `Player {userId}`
	return names[userId]
end

local function isHidden(userId: number): boolean
	if userId == game.CreatorId or HIDDEN_IDS[userId] then
		return true
	end
	return HIDDEN_NAMES[string.lower(nameFor(userId))] == true
end

-- Builds one board and returns its row labels (front and back faces).
local function buildBoard(parent: Instance, def: BoardDef, cframe: CFrame): { { TextLabel } }
	local board = Instance.new("Part")
	board.Name = def.store
	board.Anchored = true
	board.Size = Vector3.new(16, 14, 1)
	board.CFrame = cframe
	board.Color = Color3.fromRGB(40, 30, 70)
	board.Material = Enum.Material.SmoothPlastic

	local faces = {}
	for _, face in { Enum.NormalId.Front, Enum.NormalId.Back } do
		local gui = Instance.new("SurfaceGui")
		gui.Face = face
		gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		gui.PixelsPerStud = 30
		gui.Parent = board

		local layout = Instance.new("UIListLayout")
		layout.SortOrder = Enum.SortOrder.LayoutOrder
		layout.Parent = gui

		local labels = {}
		for i = 0, ROWS do
			local label = Instance.new("TextLabel")
			label.LayoutOrder = i
			label.Size = UDim2.fromScale(1, 1 / (ROWS + 1))
			label.BackgroundTransparency = 1
			label.Font = Enum.Font.FredokaOne
			label.TextScaled = true
			label.TextColor3 = if i == 0 then def.color else Color3.new(1, 1, 1)
			label.Text = if i == 0 then def.title else ""
			label.Parent = gui
			if i > 0 then
				table.insert(labels, label)
			end
		end
		table.insert(faces, labels)
	end
	board.Parent = parent
	return faces
end

local function writeScore(def: BoardDef, store: OrderedDataStore, player: Player)
	local data = DataService.get(player)
	if data and not isHidden(player.UserId) then
		local score = encode(def, def.value(data))
		pcall(function()
			store:SetAsync(tostring(player.UserId), score)
		end)
	end
end

local function refresh(def: BoardDef, store: OrderedDataStore, faces: { { TextLabel } })
	for _, player in Players:GetPlayers() do
		writeScore(def, store, player)
	end

	local ok, pages = pcall(function()
		return store:GetSortedAsync(false, ROWS + EXTRA_ROWS)
	end)
	if not ok then
		warn(`[LeaderboardService] Could not read {def.title}: {pages}`)
		return
	end
	local entries = {}
	for _, entry in (pages :: DataStorePages):GetCurrentPage() do
		if #entries < ROWS and not isHidden(tonumber(entry.key) or 0) then
			table.insert(entries, entry)
		end
	end
	for _, labels in faces do
		for i, label in labels do
			local entry = entries[i]
			label.Text = if entry
				then `{i}. {nameFor(tonumber(entry.key) or 0)}  {def.format(
					decode(def, entry.value)
				)}`
				else ""
		end
	end
end

function LeaderboardService.start()
	for _, oldName in { "RebirthBoard", "Leaderboards" } do
		local old = workspace:FindFirstChild(oldName)
		if old then
			old:Destroy()
		end
	end
	local folder = Instance.new("Folder")
	folder.Name = "Leaderboards"
	folder.Parent = workspace

	local middle = (#BOARDS + 1) / 2
	for i, def in BOARDS do
		local faces = buildBoard(
			folder,
			def,
			Layout.LeaderboardCFrame * CFrame.new((i - middle) * BOARD_SPACING, 0, 0)
		)
		local ok, store = pcall(function()
			return DataStoreService:GetOrderedDataStore(def.store)
		end)
		if not ok then
			warn(`[LeaderboardService] {def.title} unavailable: {store}`)
			continue
		end
		stores[def] = store
		task.spawn(function()
			task.wait(10) -- let the first players' data load
			while true do
				refresh(def, store, faces)
				task.wait(Settings.LeaderboardRefreshSeconds)
			end
		end)
	end
	-- Runs before DataService forgets them: its PlayerRemoving save yields first.
	Players.PlayerRemoving:Connect(function(player: Player)
		for def, store in stores do
			task.spawn(writeScore, def, store, player)
		end
	end)
end

return LeaderboardService
