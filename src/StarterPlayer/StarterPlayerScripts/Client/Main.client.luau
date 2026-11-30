--!strict
-- Client entry point: starts the state mirror, then the UI controllers in order.
local Players = game:GetService("Players")

local Client = script.Parent

-- Phones play sideways only. StarterGui sets this too; setting it here also covers old places.
local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui") :: PlayerGui
playerGui.ScreenOrientation = Enum.ScreenOrientation.LandscapeSensor

type Controller = { start: () -> () }

local State = require(Client:WaitForChild("State")) :: Controller
local Controllers = Client:WaitForChild("Controllers")

State.start()

-- UIController first: the others add their menus to it.
local order = {
	"UIController",
	"ShopController",
	"DiceShopController",
	"InventoryController",
	"PotionsController",
	"PetsController",
	"RollRevealController",
	"UpgradeController",
	"RebirthController",
	"IndexController",
	"CosmeticsController", -- after Index, so it is the last tile in the left menu grid
	"RewardsController",
	"FusionController",
	"GamePassController",
	"ProductCardController",
	"MusicController",
	"GuideController",
	"GiftController",
	"AnnouncementController",
	"EventController",
	"EffectsController",
	"TradeController",
	"MultiplierController",
	"CameraController",
	"RainbowController",
	"KeybindController",
	"DiceBarController",
}

for _, name in order do
	local controller = require(Controllers:WaitForChild(name)) :: Controller
	controller.start()
end

print("Brainrot Spinner client started")
