--!strict
local rgb, v3 = Color3.fromRGB, Vector3.new

local SKIN = rgb(230, 190, 160)
local CHIMP = rgb(110, 75, 50)
local GRAY = rgb(150, 150, 160)

return {
	{
		id = "chimpanzini_bananini",
		displayName = "Chimpanzini Bananini",
		price = 2200000,
		incomePerSecond = 73000,
		look = {
			body = { shape = "Cylinder", size = v3(2.4, 3.6, 2.4), color = rgb(255, 225, 60) },
			head = { shape = "Ball", size = v3(1.8, 1.8, 1.8), color = CHIMP },
			snout = { color = rgb(220, 180, 150), length = 0.4 },
			ears = { color = rgb(220, 180, 150) },
			legs = { count = 2, length = 1, color = CHIMP },
		},
	},
	{
		id = "lirili_larila",
		displayName = "Lirilì Larilà",
		price = 2900000,
		incomePerSecond = 98000,
		look = {
			body = { shape = "Cylinder", size = v3(2.4, 3, 2.4), color = rgb(70, 150, 70) },
			head = { shape = "Ball", size = v3(2, 2, 2), color = GRAY },
			snout = { color = GRAY, length = 1.6 },
			ears = { color = GRAY },
			legs = { count = 2, length = 1.2, color = GRAY, shoes = rgb(140, 90, 50) },
			props = { spikes = true },
		},
	},
	{
		id = "bombombini_gusini",
		displayName = "Bombombini Gusini",
		price = 3900000,
		incomePerSecond = 130000,
		look = {
			body = {
				shape = "Block",
				size = v3(2.4, 2, 4.4),
				color = rgb(150, 155, 165),
				material = Enum.Material.Metal,
			},
			head = { shape = "Ball", size = v3(1.4, 1.4, 1.4), color = rgb(245, 245, 245) },
			neck = 0.8,
			snout = { color = rgb(250, 160, 40), length = 0.6 },
			wings = rgb(120, 125, 135),
			props = { propeller = true },
		},
	},
	{
		id = "cappuccino_assassino",
		displayName = "Cappuccino Assassino",
		price = 5400000,
		incomePerSecond = 180000,
		look = {
			body = { shape = "Cylinder", size = v3(2.2, 2.8, 2.2), color = rgb(240, 240, 235) },
			legs = { count = 2, length = 1.2, color = rgb(30, 30, 30) },
			props = { coffee = true, glasses = true, bat = rgb(200, 200, 210) },
		},
	},
	{
		id = "trippi_troppi",
		displayName = "Trippi Troppi",
		price = 7200000,
		incomePerSecond = 240000,
		look = {
			body = { shape = "Ball", size = v3(2.8, 2.2, 3.2), color = rgb(255, 140, 110) },
			stripes = rgb(255, 190, 160),
			head = { shape = "Ball", size = v3(1.6, 1.6, 1.6), color = rgb(230, 160, 120) },
			ears = { color = rgb(230, 160, 120) },
			tail = rgb(255, 140, 110),
			legs = { count = 4, length = 1, color = rgb(230, 160, 120) },
		},
	},
	{
		id = "boneca_ambalabu",
		displayName = "Boneca Ambalabu",
		price = 9900000,
		incomePerSecond = 330000,
		look = {
			body = { shape = "Cylinder", size = v3(3, 1.6, 3), color = rgb(40, 40, 45) },
			head = { shape = "Ball", size = v3(2, 1.6, 2), color = rgb(90, 170, 70) },
			legs = { count = 2, length = 2, color = SKIN },
		},
	},
}
