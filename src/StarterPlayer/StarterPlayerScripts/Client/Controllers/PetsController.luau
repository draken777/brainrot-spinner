--!strict
-- Pets menu (opened at the Pets stall) to buy and equip pets, and drawing every player's
-- equipped pet following them around. Pets are drawn on each client from the "Pet" attribute.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local BrainrotModel = require(ReplicatedStorage.Shared.Models.BrainrotModel)
local Format = require(ReplicatedStorage.Shared.Util.Format)
local Net = require(ReplicatedStorage.Shared.Net)
local Pets = require(ReplicatedStorage.Shared.Config.Pets)
local Rarities = require(ReplicatedStorage.Shared.Config.Rarities)
local State = require(script.Parent.Parent.State)
local BrainrotViewport = require(script.Parent.Parent.Ui.BrainrotViewport)
local Components = require(script.Parent.Parent.Ui.Components)
local UIController = require(script.Parent.UIController)

local Theme = Components.Theme
local label = Components.label

local PetsController = {}

local FOLLOW_OFFSET = Vector3.new(3, -1.5, 3) -- behind and to the right of the owner
local FOLLOW_SPEED = 8

type Row = { def: Pets.PetDef, button: TextButton }
type Follower = { model: Model, petId: string }

local buyPet = Net.event("BuyPet")
local equipPet = Net.event("EquipPet")
local rows: { Row } = {}
local followers: { [Player]: Follower } = {}
local folder: Folder

-- Pets reuse the brainrot model builder; it only needs a name, rarity and look.
local function buildPet(def: Pets.PetDef): Model
	local model = BrainrotModel.buildPreview(def :: any)
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.CanQuery = false
			part.CanTouch = false
		end
	end
	return model
end

local function refresh()
	local data = State.data
	local cash = State.cash()
	for _, row in rows do
		local owned = data and data.pets[row.def.id]
		if data and data.equippedPet == row.def.id then
			row.button.Text = "Unequip"
			row.button.BackgroundColor3 = Theme.Blue
		elseif owned then
			row.button.Text = "Equip"
			row.button.BackgroundColor3 = Theme.Purple
		else
			row.button.Text = Format.money(row.def.price)
			row.button.BackgroundColor3 = if cash >= row.def.price
				then Theme.Green
				else Theme.Disabled
		end
	end
end

local function onRowClick(def: Pets.PetDef)
	local data = State.data
	if not data then
		return
	end
	if data.equippedPet == def.id then
		equipPet:FireServer("")
	elseif data.pets[def.id] then
		equipPet:FireServer(def.id)
	else
		buyPet:FireServer(def.id)
	end
end

local function buildPanel()
	local content = UIController.addPanel("Pets", "Pets", Theme.Purple, refresh, false)
	label({
		LayoutOrder = 0,
		Size = UDim2.new(1, -8, 0, 24),
		Text = "Your equipped pet follows you and boosts your cash or luck.",
		TextColor3 = Theme.Muted,
		MaxTextSize = 18,
		Parent = content,
	})
	for i, def in Pets.list do
		local card = Components.card(content, i, 84)
		BrainrotViewport.create(def :: any, card, UDim2.fromOffset(0, 0), UDim2.fromOffset(68, 68))
		local rarityColor = Rarities[def.rarity].color
		label({
			Position = UDim2.fromOffset(76, 2),
			Size = UDim2.new(1, -220, 0, 30),
			RichText = true,
			Text = `{def.displayName} | <font color="#{rarityColor:ToHex()}">{def.rarity}</font>`,
			TextXAlignment = Enum.TextXAlignment.Left,
			MaxTextSize = 22,
			Parent = card,
		})
		label({
			Position = UDim2.fromOffset(76, 36),
			Size = UDim2.new(1, -220, 0, 24),
			Text = `+{math.floor(def.cash * 100)}% cash  ·  +{math.floor(def.luck * 100)}% luck`,
			TextColor3 = Theme.Green,
			TextXAlignment = Enum.TextXAlignment.Left,
			MaxTextSize = 20,
			Parent = card,
		})
		local button = Components.button({
			Text = "",
			Size = UDim2.fromOffset(130, 48),
			AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.fromScale(1, 0.5),
			Parent = card,
		}, function()
			onRowClick(def)
		end)
		table.insert(rows, { def = def, button = button })
	end
	State.changed:Connect(refresh)
	State.cashChanged:Connect(refresh)
end

-- Keeps one follower model per player in sync with their "Pet" attribute.
local function syncFollower(player: Player)
	local petId = player:GetAttribute("Pet")
	local current = followers[player]
	if current and current.petId == petId then
		return
	end
	if current then
		current.model:Destroy()
		followers[player] = nil
	end
	local def = if type(petId) == "string" then Pets.byId[petId] else nil
	if def then
		local model = buildPet(def)
		local root = player.Character
			and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root then
			model:PivotTo(root.CFrame * CFrame.new(FOLLOW_OFFSET)) -- start beside the owner, not at the origin
		end
		model.Parent = folder
		followers[player] = { model = model, petId = def.id }
	end
end

local function watch(player: Player)
	player:GetAttributeChangedSignal("Pet"):Connect(function()
		syncFollower(player)
	end)
	syncFollower(player)
end

local function follow(dt: number)
	local now = os.clock()
	for player, follower in followers do
		local root = player.Character
			and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root then
			local bob = math.sin(now * 4) * 0.3
			local target = root.CFrame * CFrame.new(FOLLOW_OFFSET + Vector3.new(0, bob, 0))
			local current = follower.model:GetPivot()
			follower.model:PivotTo(current:Lerp(target, math.min(1, dt * FOLLOW_SPEED)))
		end
	end
end

function PetsController.start()
	buildPanel()
	folder = Instance.new("Folder")
	folder.Name = "ClientPets"
	folder.Parent = workspace

	Players.PlayerAdded:Connect(watch)
	Players.PlayerRemoving:Connect(function(player: Player)
		local follower = followers[player]
		followers[player] = nil
		if follower then
			follower.model:Destroy()
		end
	end)
	for _, player in Players:GetPlayers() do
		watch(player)
	end
	RunService.RenderStepped:Connect(follow)
end

return PetsController
