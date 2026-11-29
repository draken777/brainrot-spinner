--!strict
-- A small box with every multiplier the player has: total Cash and Luck, and under each the
-- active parts (rebirths, upgrades, potions, pet, friends, Luck Boost pass). Where it sits comes
-- from UiStyle.Multipliers.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Economy = require(ReplicatedStorage.Shared.Economy)
local GamePasses = require(ReplicatedStorage.Shared.Config.GamePasses)
local UiStyle = require(ReplicatedStorage.Shared.Config.UiStyle)
local State = require(script.Parent.Parent.State)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local create, label = Components.create, Components.label

local MultiplierController = {}

local STYLE = UiStyle.Multipliers
local LINE = STYLE.LineHeight

local player = Players.LocalPlayer

-- "x2.5" with at most 2 decimals and no trailing zeros.
local function times(value: number): string
	local text = string.format("%.2f", value):gsub("%.?0+$", "")
	return `x{text}`
end

local function total(parts: { Economy.Part }): number
	local result = 1
	for _, part in parts do
		result *= part.multiplier
	end
	return result
end

function MultiplierController.start()
	local box = create("Frame", {
		Name = "Multipliers",
		AnchorPoint = STYLE.AnchorPoint,
		Position = STYLE.Position,
		Size = UDim2.fromOffset(STYLE.Width, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		BackgroundColor3 = Theme.Background,
		BackgroundTransparency = 0.25,
		Parent = UIController.corner(), -- scales with the corner block it sits in
	}, {
		Components.corner(12),
		Components.stroke(Theme.Outline, 3),
		Components.padding(4),
		create(
			"UIListLayout",
			{ SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 1) }
		),
		create("UIScale", { Scale = STYLE.Scale }),
	})

	local lines: { TextLabel } = {}
	local function line(index: number, text: string, color: Color3, size: number)
		local item = lines[index]
		if not item then
			item = label({
				LayoutOrder = index,
				Size = UDim2.new(1, 0, 0, LINE),
				TextXAlignment = Enum.TextXAlignment.Left,
				Parent = box,
			})
			Components.textOutline(item, 2)
			lines[index] = item
		end
		item.Text = text
		item.TextColor3 = color
		item.Size = UDim2.new(1, 0, 0, size)
		item.Visible = true
	end

	local function refresh()
		local data = State.data
		if not data then
			return
		end
		local count = 0
		local function add(text: string, color: Color3, size: number)
			count += 1
			line(count, text, color, size)
		end
		local cash = Economy.cashParts(data)
		add(`Cash {times(total(cash))}`, Theme.Cash, LINE + 4)
		for _, part in cash do
			if part.multiplier ~= 1 then
				add(`  {part.name} {times(part.multiplier)}`, Theme.Muted, LINE - 4)
			end
		end
		local luck = Economy.luckParts(data)
		if GamePasses.owns(player, "luck") then
			table.insert(luck, { name = "Luck Boost", multiplier = GamePasses.LuckMultiplier })
		end
		add(`Luck {times(total(luck))}`, Theme.Purple, LINE + 4)
		for _, part in luck do
			if part.multiplier ~= 1 then
				add(`  {part.name} {times(part.multiplier)}`, Theme.Muted, LINE - 4)
			end
		end
		for i = count + 1, #lines do
			lines[i].Visible = false
		end
	end

	State.changed:Connect(refresh)
	-- Potions wear off over time, so check every second too.
	task.spawn(function()
		while true do
			refresh()
			task.wait(1)
		end
	end)
end

return MultiplierController
