--!strict
-- The Inventory's Potions tab: picture cards of the potions the player holds (or has running),
-- each with how many they have and the time left on an active one. The player picks one and uses
-- it with the bar's Use button. Only one Luck and one Cash potion can run at a time.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Format = require(ReplicatedStorage.Shared.Util.Format)
local Potions = require(ReplicatedStorage.Shared.Config.Potions)
local Components = require(script.Parent.Components)

local Theme = Components.Theme
local create, label = Components.create, Components.label

local InventoryPotions = {}

export type CellFn = (
	order: number,
	build: (Frame) -> (),
	text: string,
	textColor: Color3,
	onClick: () -> ()
) -> UIStroke

local function held(data: any, id: string): number
	return if data and data.potions then data.potions[id] or 0 else 0
end

local function secondsLeft(data: any, id: string, now: number): number
	return if data and data.boosts then math.max(0, (data.boosts[id] or 0) - now) else 0
end

-- Another strength of the same kind that is running now, if any.
function InventoryPotions.blocker(
	data: any,
	def: Potions.PotionDef,
	now: number
): Potions.PotionDef?
	for _, other in Potions.list do
		if
			other.kind == def.kind
			and other.id ~= def.id
			and secondsLeft(data, other.id, now) > 0
		then
			return other
		end
	end
	return nil
end

-- Whether the picked potion can be used right now (the server checks again).
function InventoryPotions.canUse(data: any, id: string?): boolean
	local def = id and Potions.byId[id]
	if not def or held(data, def.id) < 1 then
		return false
	end
	local now = os.time()
	return InventoryPotions.blocker(data, def, now) == nil
		and secondsLeft(data, def.id, now) + def.seconds <= def.maxSeconds
end

-- Changes whenever the tab needs drawing again: counts, the pick, and (while one runs) the time.
function InventoryPotions.key(data: any, selected: string?): string
	local now = os.time()
	local parts = { "potions", tostring(selected) }
	for _, def in Potions.list do
		local left = secondsLeft(data, def.id, now)
		table.insert(parts, `{def.id}={held(data, def.id)}/{left}`)
	end
	return table.concat(parts, ",")
end

-- Draws the cards with the Inventory's `cell`; tapping one calls `pick` with its id.
function InventoryPotions.draw(
	grid: Frame,
	cell: CellFn,
	data: any,
	selected: string?,
	pick: (string) -> ()
)
	local now = os.time()
	local any = false
	for i, def in Potions.list do
		local count = held(data, def.id)
		local left = secondsLeft(data, def.id, now)
		if count > 0 or left > 0 then
			any = true
			local text = if left > 0 then `x{count} · {Format.duration(left)}` else `x{count}`
			local outline = cell(
				i,
				function(frame)
					create("Frame", {
						Size = UDim2.fromScale(1, 1),
						BackgroundColor3 = Theme.Card,
						Parent = frame,
					}, {
						Components.corner(12),
						Components.stroke(def.color, 3),
						create("ImageLabel", {
							AnchorPoint = Vector2.new(0.5, 0.5),
							Position = UDim2.fromScale(0.5, 0.56),
							Size = UDim2.fromScale(0.75, 0.75),
							BackgroundTransparency = 1,
							Image = def.image,
							ScaleType = Enum.ScaleType.Fit,
						}),
					})
					local name = label({
						Position = UDim2.fromOffset(4, 2),
						Size = UDim2.new(1, -8, 0, 20),
						Text = `{if def.kind == "luck" then "Luck" else "Cash"} x{def.multiplier}`,
						MaxTextSize = 16,
						Parent = frame,
					})
					Components.textOutline(name, 2)
				end,
				text,
				if left > 0 then Theme.Green else Theme.Text,
				function()
					pick(def.id)
				end
			)
			if selected == def.id then
				outline.Thickness = 4
			end
		end
	end
	if not any then
		label({
			Size = UDim2.new(1, 0, 0, 40),
			Text = "No potions. Buy some at the Potions stall!",
			TextColor3 = Theme.Muted,
			MaxTextSize = 20,
			Parent = grid,
		})
	end
end

return InventoryPotions
