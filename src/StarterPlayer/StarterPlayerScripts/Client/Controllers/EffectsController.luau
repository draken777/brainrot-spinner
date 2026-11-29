--!strict
-- Juice: toasts and sounds for server messages, "+$" popups, bobbing brainrots,
-- and hiding sell prompts on other players' brainrots.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local State = require(script.Parent.Parent.State)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local EffectsController = {}

local TAG = "Brainrot"
local BOB_DISTANCE = 150

local player = Players.LocalPlayer
-- Each part's offset from the model's resting pivot (sent by the server as RestOffset).
-- Animating parts from these offsets keeps them together even when streaming drops and
-- re-sends some parts mid-bob.
type Bob = { base: CFrame, phase: number, style: number, parts: { [BasePart]: CFrame } }

-- Idle animations. Each placed brainrot gets one at random, so a base isn't all in step.
-- Each takes the time (with the brainrot's own phase) and returns its pose relative to the rest
-- spot.
local IDLE_STYLES: { (t: number) -> CFrame } = {
	-- Bounce: quick hops with a little sway.
	function(t)
		return CFrame.new(0, math.abs(math.sin(t * 3)) * 0.6, 0)
			* CFrame.Angles(0, math.sin(t * 1.5) * 0.25, 0)
	end,
	-- Spin: a slow full turn while floating up and down.
	function(t)
		return CFrame.new(0, 0.3 + math.sin(t * 2) * 0.25, 0) * CFrame.Angles(0, t * 0.9, 0)
	end,
	-- Wiggle: rocks side to side like it's dancing.
	function(t)
		return CFrame.new(0, math.abs(math.sin(t * 4)) * 0.2, 0)
			* CFrame.Angles(0, 0, math.sin(t * 4) * 0.18)
	end,
	-- Big hop: a high jump with a spin every couple of seconds, then a rest.
	function(t)
		local cycle = (t * 0.5) % 1
		if cycle > 0.35 then
			return CFrame.identity
		end
		local progress = cycle / 0.35
		return CFrame.new(0, math.sin(progress * math.pi) * 1.6, 0)
			* CFrame.Angles(0, progress * math.pi * 2, 0)
	end,
}
local bobbing: { [Model]: Bob } = {}

local function showCashPopup(amount: number)
	local cashLabel = UIController.cashLabel
	if not cashLabel then
		return
	end
	local popup = Components.label({
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5 + (math.random() - 0.5) * 0.4, 0.5),
		Size = UDim2.fromOffset(120, 28),
		Text = `+{Format.money(amount)}`,
		TextColor3 = Components.Theme.Green,
		TextStrokeTransparency = 0.3,
		MaxTextSize = 22,
		Parent = cashLabel,
	})
	local tween = TweenService:Create(
		popup,
		TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{
			Position = popup.Position - UDim2.fromOffset(0, 50), -- the cash sits at the bottom, so float up
			TextTransparency = 1,
			TextStrokeTransparency = 1,
		}
	)
	tween.Completed:Once(function()
		popup:Destroy()
	end)
	tween:Play()
end

local function hidePromptIfNotMine(instance: Instance)
	if
		instance:IsA("ProximityPrompt")
		and instance:GetAttribute("OwnerUserId") ~= player.UserId
	then
		instance.Enabled = false
	end
end

local function onBrainrotAdded(instance: Instance)
	if not instance:IsA("Model") then
		return
	end
	local base = instance:GetAttribute("RestPivot")
	local bob: Bob = {
		base = if typeof(base) == "CFrame" then base else instance:GetPivot(),
		phase = math.random() * math.pi * 2,
		style = math.random(1, #IDLE_STYLES),
		parts = {},
	}
	bobbing[instance] = bob

	local function track(descendant: Instance)
		hidePromptIfNotMine(descendant)
		if descendant:IsA("BasePart") then
			-- Prefer the server's RestOffset: a part this client already moved (or one streaming
			-- re-sent mid-bob) would give a wrong offset and drift off, like loose eyes.
			local offset = descendant:GetAttribute("RestOffset")
			bob.parts[descendant] = if typeof(offset) == "CFrame"
				then offset
				else bob.base:ToObjectSpace(descendant.CFrame)
		end
	end
	for _, descendant in instance:GetDescendants() do
		track(descendant)
	end
	instance.DescendantAdded:Connect(track)
	instance.DescendantRemoving:Connect(function(descendant: Instance)
		if descendant:IsA("BasePart") then
			bob.parts[descendant] = nil
		end
	end)
end

local function animate()
	local camera = workspace.CurrentCamera
	local now = os.clock()
	for _, info in bobbing do
		if (info.base.Position - camera.CFrame.Position).Magnitude < BOB_DISTANCE then
			local pose = info.base * IDLE_STYLES[info.style](now + info.phase)
			for part, offset in info.parts do
				part.CFrame = pose * offset
			end
		end
	end
end

function EffectsController.start()
	Net.event("Notify").OnClientEvent:Connect(function(text: string, kind: string)
		UIController.toast(text, kind)
		Components.playSound(kind)
	end)

	State.cashChanged:Connect(function(new: number, old: number)
		if new > old then
			showCashPopup(new - old)
		end
	end)

	CollectionService:GetInstanceAddedSignal(TAG):Connect(onBrainrotAdded)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(instance: Instance)
		bobbing[instance :: Model] = nil
	end)
	for _, instance in CollectionService:GetTagged(TAG) do
		onBrainrotAdded(instance)
	end
	RunService.RenderStepped:Connect(animate)
end

return EffectsController
