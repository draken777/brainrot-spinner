--!strict
-- Builds the plots, gives each joining player a free one, and sends them there when they spawn.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Economy = require(ReplicatedStorage.Shared.Economy)
local Icons = require(ReplicatedStorage.Shared.Config.Icons)
local Settings = require(ReplicatedStorage.Shared.Config.Settings)
local Signal = require(ReplicatedStorage.Shared.Util.Signal)
local Layout = require(script.Parent.Parent.World.Layout)
local PlotBuilder = require(script.Parent.Parent.World.PlotBuilder)

type Plot = PlotBuilder.Plot

local TRIM_COLORS = {
	Color3.fromRGB(255, 90, 170),
	Color3.fromRGB(90, 170, 255),
	Color3.fromRGB(255, 200, 60),
	Color3.fromRGB(150, 100, 255),
	Color3.fromRGB(255, 120, 60),
	Color3.fromRGB(60, 220, 200),
	Color3.fromRGB(255, 80, 80),
	Color3.fromRGB(120, 230, 90),
}
local LOCKED_COLOR = Color3.fromRGB(35, 32, 50) -- dark and empty until its rebirth
local UNLOCKED_COLOR = Color3.fromRGB(235, 235, 245)

local PlotService = {}

-- Fires when a player gets a plot.
PlotService.plotAssigned = Signal.new() :: Signal.Signal<Player>

local plots: { Plot } = {}
local byPlayer: { [Player]: Plot } = {}

local function setSign(plot: Plot, text: string)
	for _, label in plot.signLabels do
		label.Text = text
	end
end

local function sendToPlot(player: Player, character: Model)
	local plot = byPlayer[player]
	if not plot or not character:WaitForChild("HumanoidRootPart", 5) then
		return
	end
	-- Face the slots, which are behind the spawn pad.
	character:PivotTo(plot.spawn.CFrame * CFrame.new(0, 4, 0) * CFrame.Angles(0, math.pi, 0))
end

local function assign(player: Player)
	if byPlayer[player] then
		return
	end
	for _, plot in plots do
		if plot.owner == nil then
			plot.owner = player
			byPlayer[player] = plot
			setSign(plot, `{player.DisplayName}'s Plot`)
			-- Lets the client's new-player guide point home, even before the plot streams in.
			player:SetAttribute("PlotSpawn", plot.spawn.Position)
			PlotService.plotAssigned:Fire(player)
			if player.Character then
				task.spawn(sendToPlot, player, player.Character)
			end
			return
		end
	end
	player:Kick("This server is full. Please join another one.")
end

local function release(player: Player)
	local plot = byPlayer[player]
	if not plot then
		return
	end
	byPlayer[player] = nil
	plot.owner = nil
	setSign(plot, "Free Plot")
	PlotService.refreshSlotsFor(plot, 0)
end

-- Teleports the player back to their plot's spawn pad.
function PlotService.sendHome(player: Player)
	if player.Character then
		task.spawn(sendToPlot, player, player.Character)
	end
end

function PlotService.allPlots(): { Plot }
	return plots
end

function PlotService.getPlot(player: Player): Plot?
	return byPlayer[player]
end

-- Shows which pedestals are open. With showLocks, each locked one says which rebirth opens it.
function PlotService.refreshSlotsFor(plot: Plot, unlocked: number, showLocks: boolean?)
	for i, slot in plot.slots do
		local isUnlocked = i <= unlocked
		slot.Color = if isUnlocked then UNLOCKED_COLOR else LOCKED_COLOR
		slot.Transparency = if isUnlocked then 0 else 0.15
		local lock = slot:FindFirstChild("LockLabel") :: BillboardGui?
		if not isUnlocked and showLocks then
			if not lock then
				-- A floating sign over the dark pedestal: the rebirth icon and "Rebirth N".
				local gui = Instance.new("BillboardGui")
				gui.Name = "LockLabel"
				gui.Size = UDim2.fromScale(4.5, 3.4)
				gui.StudsOffsetWorldSpace = Vector3.new(0, 2.6, 0)
				gui.MaxDistance = 80
				local icon = Instance.new("ImageLabel")
				icon.AnchorPoint = Vector2.new(0.5, 0)
				icon.Position = UDim2.fromScale(0.5, 0)
				icon.Size = UDim2.fromScale(0.55, 0.55)
				icon.SizeConstraint = Enum.SizeConstraint.RelativeYY
				icon.BackgroundTransparency = 1
				icon.Image = Icons.Rebirth or ""
				icon.ScaleType = Enum.ScaleType.Fit
				icon.Parent = gui
				local text = Instance.new("TextLabel")
				text.Position = UDim2.fromScale(0, 0.55)
				text.Size = UDim2.fromScale(1, 0.42)
				text.BackgroundTransparency = 1
				text.Font = Enum.Font.FredokaOne
				text.TextScaled = true
				text.TextColor3 = Color3.fromRGB(255, 120, 200)
				text.Parent = gui
				local outline = Instance.new("UIStroke")
				outline.Color = Color3.fromRGB(20, 10, 35)
				outline.Thickness = 2
				outline.Parent = text
				gui.Parent = slot
				lock = gui
			end
			((lock :: BillboardGui):FindFirstChildOfClass("TextLabel") :: TextLabel).Text =
				`Rebirth {Economy.rebirthForSlot(i)}`
		elseif lock then
			lock:Destroy()
		end
	end
end

-- Shows which slots the player can use, and which rebirth opens the rest.
function PlotService.refreshSlots(player: Player, unlocked: number)
	local plot = byPlayer[player]
	if plot then
		PlotService.refreshSlotsFor(plot, unlocked, true)
	end
end

function PlotService.start()
	local old = workspace:FindFirstChild("Plots")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "Plots"
	folder.Parent = workspace

	for i = 1, Settings.PlotCount do
		local column = (i - 1) % Layout.PlotsPerRow
		local side = if i <= Layout.PlotsPerRow then 1 else -1
		local position = Vector3.new(
			(column - (Layout.PlotsPerRow - 1) / 2) * Layout.PlotSpacingX,
			0,
			side * Layout.PlotRowZ
		)
		-- Rotate the far row so every plot's front faces the corridor in the middle.
		local origin = CFrame.new(position) * CFrame.Angles(0, if side == 1 then 0 else math.pi, 0)
		local plot = PlotBuilder.build(i, origin, TRIM_COLORS[(i - 1) % #TRIM_COLORS + 1], folder)
		PlotService.refreshSlotsFor(plot, 0)
		table.insert(plots, plot)
	end

	local function onPlayerAdded(player: Player)
		player.CharacterAdded:Connect(function(character)
			sendToPlot(player, character)
		end)
		assign(player)
	end

	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(release)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
end

return PlotService
