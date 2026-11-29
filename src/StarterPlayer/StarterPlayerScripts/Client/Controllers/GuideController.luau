--!strict
-- First-time guide: a glowing line from the player to where they should go next, a light
-- beacon there, and a hint at the top of the screen. It walks a new player through
-- buy dice -> roll it -> see the brainrot at the base, then turns itself off.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local State = require(script.Parent.Parent.State)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local GuideController = {}

local HOME_STEP_SECONDS = 60 -- the last step ends on its own after this long
local COLOR = Color3.fromRGB(255, 220, 60)

type Step = { hint: string, target: Vector3? }

local player = Players.LocalPlayer
local hint: TextLabel
local beacon: Part
local beaconLabel: TextLabel
local beam: Beam
local targetAttachment: Attachment
local finished = false
local homeStepStarted: number? = nil
local checkedReturning = false

local function hasAny(map: { [string]: any }?): boolean
	if not map then
		return false
	end
	for _, value in map do
		if value == true or (type(value) == "number" and value > 0) then
			return true
		end
	end
	return false
end

local function position(instance: Instance, name: string): Vector3?
	local value = instance:GetAttribute(name)
	return if typeof(value) == "Vector3" then value else nil
end

-- What the player should do next, or nil when the guide is over.
local function currentStep(): Step?
	local data = State.data
	if finished or not data then
		return nil
	end
	-- Players who already own a brainrot when they join don't need the guide.
	if not checkedReturning then
		checkedReturning = true
		if hasAny(data.ownedEver) then
			finished = true
			return nil
		end
	end
	if not hasAny(data.ownedEver) then
		if hasAny(data.dice) then
			return { hint = "Pick your dice from the hotbar, then click to roll it!" }
		end
		return {
			hint = "Follow the yellow line to the Dice Shop and buy a dice!",
			target = position(ReplicatedStorage, "DiceShopPosition"),
		}
	end
	-- Their first brainrot is waiting on its pedestal: walk them home once.
	homeStepStarted = homeStepStarted or os.clock()
	if os.clock() - (homeStepStarted :: number) > HOME_STEP_SECONDS then
		finished = true
		return nil
	end
	if next(data.placed) == nil then
		return {
			hint = "Open your Inventory, press Hold, then place your brainrot on a pedestal at your base!",
			target = position(player, "PlotSpawn"),
		}
	end
	return {
		hint = "Your brainrot earns money! Step on the green cash pad at your base to collect it.",
		target = position(player, "PlotSpawn"),
	}
end

local function build()
	local gui = UIController.cashLabel
		and UIController.cashLabel:FindFirstAncestorOfClass("ScreenGui")
	hint = Components.label({
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -110),
		Size = UDim2.new(0.6, 0, 0, 36),
		Text = "",
		TextColor3 = COLOR,
		TextStrokeTransparency = 0,
		MaxTextSize = 28,
		Visible = false,
		Parent = gui,
	})

	beacon = Instance.new("Part")
	beacon.Name = "GuideBeacon"
	beacon.Anchored = true
	beacon.CanCollide = false
	beacon.CanQuery = false
	beacon.CanTouch = false
	beacon.CastShadow = false
	beacon.Shape = Enum.PartType.Cylinder
	beacon.Size = Vector3.new(60, 3, 3)
	beacon.Material = Enum.Material.Neon
	beacon.Color = COLOR
	beacon.Transparency = 0.45
	targetAttachment = Instance.new("Attachment")
	targetAttachment.Parent = beacon

	local billboard = Instance.new("BillboardGui")
	billboard.Size = UDim2.fromScale(12, 3)
	billboard.StudsOffsetWorldSpace = Vector3.new(0, 34, 0)
	billboard.AlwaysOnTop = true
	billboard.Parent = beacon
	beaconLabel = Components.label({
		Size = UDim2.fromScale(1, 1),
		Text = "GO HERE",
		TextColor3 = COLOR,
		TextStrokeTransparency = 0,
		MaxTextSize = 40,
		Parent = billboard,
	})

	beam = Instance.new("Beam")
	beam.Color = ColorSequence.new(COLOR)
	beam.LightEmission = 1
	beam.FaceCamera = true
	beam.Width0, beam.Width1 = 0.6, 0.6
	beam.Transparency = NumberSequence.new(0.2)
	beam.Segments = 1
	beam.Attachment1 = targetAttachment
	beam.Parent = beacon
end

local function update()
	local step = currentStep()
	hint.Visible = step ~= nil
	local root = player.Character
		and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local target = step and step.target
	if step then
		hint.Text = step.hint
	end
	if not target or not root then
		beacon.Parent = nil
		return
	end

	-- The beacon stands on the target; the line runs from the player's feet to it.
	beacon.CFrame = CFrame.new(target + Vector3.new(0, 30, 0)) * CFrame.Angles(0, 0, math.rad(90))
	targetAttachment.WorldPosition = target + Vector3.new(0, 0.5, 0)
	local feet = root:FindFirstChild("GuideAttachment") :: Attachment?
	if not feet then
		local attachment = Instance.new("Attachment")
		attachment.Name = "GuideAttachment"
		attachment.Position = Vector3.new(0, -2.5, 0)
		attachment.Parent = root
		feet = attachment
	end
	beam.Attachment0 = feet
	local distance = (root.Position - target).Magnitude
	beaconLabel.Text = `GO HERE  {math.floor(distance)}m`
	beacon.Parent = workspace

	if State.data and next(State.data.placed) ~= nil and State.data.totalEarned > 0 then
		finished = true -- placed their first brainrot and collected its cash
	end
end

function GuideController.start()
	build()
	-- A light check a few times a second is plenty for a guide.
	local elapsed = 0
	local connection: RBXScriptConnection
	connection = RunService.Heartbeat:Connect(function(dt: number)
		elapsed += dt
		if elapsed >= 0.2 then
			elapsed = 0
			update()
			if finished then
				hint.Visible = false
				beacon:Destroy()
				connection:Disconnect()
			end
		end
	end)
end

return GuideController
