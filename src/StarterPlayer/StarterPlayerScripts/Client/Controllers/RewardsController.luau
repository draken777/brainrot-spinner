--!strict
-- Rewards menu: the 7-day login calendar (day 7 is a rare dice) and today's quests, which pay gems.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Economy = require(ReplicatedStorage.Shared.Economy)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Rewards = require(ReplicatedStorage.Shared.Config.Rewards)
local State = require(script.Parent.Parent.State)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local create, label = Components.create, Components.label

local RewardsController = {}

type QuestRow = {
	def: Rewards.QuestDef,
	progressLabel: TextLabel,
	setProgress: (number) -> (),
	button: TextButton,
}
type DayTile = { frame: Frame, stroke: UIStroke, prizeLabel: TextLabel }

local claimDaily = Net.event("ClaimDaily")
local claimQuest = Net.event("ClaimQuest")

local function secondsUntilTomorrow(): number
	return (Rewards.today() + 1) * 86400 - os.time()
end

-- "$1.2K + 2 gems" for a prize, using the player's current income.
function RewardsController.describe(prize: Rewards.Prize, income: number): string
	local parts = {}
	if prize.cashSeconds then
		table.insert(parts, Format.money(Rewards.cashFor(prize, income)))
	end
	if prize.rareDice then
		table.insert(parts, Rewards.rareDiceFor(income).displayName)
	end
	if prize.potion then
		table.insert(parts, "Luck Potion")
	end
	if prize.gems then
		table.insert(parts, `{prize.gems} gems`)
	end
	return table.concat(parts, " + ")
end

local function buildCalendar(content: ScrollingFrame): { DayTile }
	local row = create("Frame", {
		LayoutOrder = 1,
		Size = UDim2.new(1, -8, 0, 96),
		BackgroundTransparency = 1,
		Parent = content,
	}, {
		create("UIListLayout", {
			FillDirection = Enum.FillDirection.Horizontal,
			Padding = UDim.new(0, 4),
			HorizontalAlignment = Enum.HorizontalAlignment.Center,
		}),
	})
	local tiles = {}
	for day = 1, #Rewards.Daily do
		local isBig = day == #Rewards.Daily
		local stroke = Components.stroke(Theme.Muted, 2)
		local frame = create("Frame", {
			Size = UDim2.new(1 / #Rewards.Daily, -4, 1, 0),
			BackgroundColor3 = if isBig then Color3.fromRGB(120, 70, 200) else Theme.Card,
			Parent = row,
		}, { Components.corner(8), stroke })
		label({
			Size = UDim2.new(1, 0, 0.3, 0),
			Text = `Day {day}`,
			TextColor3 = if isBig then Theme.Yellow else Theme.Text,
			MaxTextSize = 18,
			Parent = frame,
		})
		local prizeLabel = label({
			Position = UDim2.fromScale(0.05, 0.32),
			Size = UDim2.fromScale(0.9, 0.64),
			Text = "",
			TextWrapped = true,
			TextColor3 = Theme.Muted,
			MaxTextSize = 14,
			Parent = frame,
		})
		table.insert(tiles, { frame = frame, stroke = stroke, prizeLabel = prizeLabel })
	end
	return tiles
end

function RewardsController.start()
	local content = UIController.addPanel("Rewards", "Daily Rewards", Theme.Purple)
	local tiles = buildCalendar(content)

	local daily = Components.card(content, 2, 54)
	local dailyLabel = label({
		Size = UDim2.new(0.62, 0, 1, 0),
		Text = "",
		TextXAlignment = Enum.TextXAlignment.Left,
		TextWrapped = true,
		MaxTextSize = 18,
		Parent = daily,
	})
	local dailyButton = Components.button({
		Size = UDim2.new(0.34, 0, 1, 0),
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.fromScale(1, 0),
		Parent = daily,
	}, function()
		claimDaily:FireServer()
	end)

	local questHeader = label({
		LayoutOrder = 3,
		Size = UDim2.new(1, -8, 0, 28),
		Text = "",
		TextColor3 = Theme.Muted,
		MaxTextSize = 20,
		Parent = content,
	})

	local rows: { QuestRow } = {}
	for i, def in Rewards.Quests do
		local card = Components.card(content, 3 + i, 70)
		label({
			Size = UDim2.new(0.62, 0, 0.45, 0),
			Text = def.displayName,
			TextXAlignment = Enum.TextXAlignment.Left,
			Parent = card,
		})
		local progressLabel = label({
			Position = UDim2.fromScale(0, 0.45),
			Size = UDim2.new(0.62, 0, 0.25, 0),
			Text = "",
			TextColor3 = Theme.Muted,
			TextXAlignment = Enum.TextXAlignment.Left,
			MaxTextSize = 16,
			Parent = card,
		})
		local _, setProgress = Components.progressBar(card, {
			Position = UDim2.fromScale(0, 0.78),
			Size = UDim2.new(0.62, 0, 0.18, 0),
			Color = Theme.Purple,
		})
		local button = Components.button({
			Size = UDim2.new(0.34, 0, 1, 0),
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.fromScale(1, 0),
			Parent = card,
		}, function()
			claimQuest:FireServer(def.id)
		end)
		table.insert(
			rows,
			{ def = def, progressLabel = progressLabel, setProgress = setProgress, button = button }
		)
	end

	local function refresh()
		local data = State.data
		if not data then
			return
		end
		local today = Rewards.today()
		local income = Economy.incomePerSecond(data)

		-- The streak continues from yesterday; a missed day starts over at day 1.
		local claimedToday = data.daily.lastDay == today
		local streak = if claimedToday
			then data.daily.streak
			elseif data.daily.lastDay == today - 1 then data.daily.streak + 1
			else 1
		local current = Rewards.dailyIndex(streak)
		for day, tile in tiles do
			tile.prizeLabel.Text = RewardsController.describe(Rewards.Daily[day], income)
			local done = day < current or (day == current and claimedToday)
			tile.stroke.Color = if day == current
				then Theme.Yellow
				elseif done then Theme.Green
				else Theme.Muted
			tile.stroke.Thickness = if day == current then 4 else 2
			tile.frame.BackgroundTransparency = if done then 0.5 else 0
		end

		if claimedToday then
			dailyLabel.Text =
				`Day {current} claimed! Next one in {Format.duration(secondsUntilTomorrow())}`
			dailyButton.Text = "Claimed"
			dailyButton.BackgroundColor3 = Theme.Disabled
		else
			dailyLabel.Text =
				`Day {current}: {RewardsController.describe(Rewards.Daily[current], income)}`
			dailyButton.Text = "Claim"
			dailyButton.BackgroundColor3 = Theme.Green
		end

		questHeader.Text =
			`Today's quests give gems  ·  new ones in {Format.duration(secondsUntilTomorrow())}`
		local isToday = data.quests.day == today
		for _, row in rows do
			local progress = if isToday then data.quests.progress[row.def.id] or 0 else 0
			local claimed = isToday and data.quests.claimed[row.def.id] == true
			row.progressLabel.Text = `{Format.formatNumber(progress)}/{Format.formatNumber(
				row.def.target
			)}  ·  reward {row.def.gems} gems`
			row.setProgress(progress / row.def.target)
			if claimed then
				row.button.Text = "Claimed"
				row.button.BackgroundColor3 = Theme.Disabled
			elseif progress >= row.def.target then
				row.button.Text = "Claim"
				row.button.BackgroundColor3 = Theme.Green
			else
				row.button.Text = "In progress"
				row.button.BackgroundColor3 = Theme.Disabled
			end
		end
	end

	State.changed:Connect(refresh)
	task.spawn(function()
		while true do
			if UIController.isOpen("Rewards") then
				refresh()
			end
			task.wait(1)
		end
	end)
	refresh()
end

return RewardsController
