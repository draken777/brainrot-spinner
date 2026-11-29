--!strict
local rgb, v3 = Color3.fromRGB, Vector3.new

local WOOD = rgb(110, 80, 50)
local CROC = rgb(70, 130, 60)

return {
	{
		id = "ballerina_cappuccina",
		displayName = "Ballerina Cappuccina",
		price = 13000000,
		incomePerSecond = 440000,
		look = {
			body = { shape = "Ball", size = v3(1.8, 2, 1.8), color = rgb(240, 190, 200) },
			head = { shape = "Cylinder", size = v3(1.8, 1.6, 1.8), color = rgb(250, 250, 250) },
			legs = {
				count = 2,
				length = 2.4,
				color = rgb(240, 190, 200),
				shoes = rgb(255, 150, 190),
			},
			props = { tutu = true, cup = rgb(250, 250, 250) },
		},
	},
	{
		id = "brr_brr_patapim",
		displayName = "Brr Brr Patapim",
		price = 18000000,
		incomePerSecond = 600000,
		look = {
			body = { shape = "Ball", size = v3(2.4, 2.4, 2.2), color = rgb(200, 160, 120) },
			snout = { color = rgb(220, 140, 110), length = 0.8 },
			legs = { count = 2, length = 2.4, color = WOOD, shoes = WOOD },
			props = { leaves = true },
		},
	},
	{
		id = "bombardino_crocodilo",
		displayName = "Bombardino Crocodilo",
		price = 24000000,
		incomePerSecond = 800000,
		look = {
			body = {
				shape = "Block",
				size = v3(2.6, 2, 5),
				color = rgb(110, 120, 90),
				material = Enum.Material.Metal,
			},
			head = { shape = "Block", size = v3(1.8, 1.4, 2.2), color = CROC },
			snout = { color = CROC, length = 2 },
			wings = rgb(110, 120, 90),
			props = { propeller = true },
		},
	},
	{
		id = "tung_tung_tung_sahur",
		displayName = "Tung Tung Tung Sahur",
		price = 33000000,
		incomePerSecond = 1100000,
		look = {
			body = {
				shape = "Cylinder",
				size = v3(2, 4, 2),
				color = rgb(170, 120, 70),
				material = Enum.Material.Wood,
			},
			legs = { count = 2, length = 1.2, color = rgb(170, 120, 70) },
			props = { bat = WOOD },
		},
	},
	{
		id = "pinguino_pizzaiolo",
		displayName = "Pinguino Pizzaiolo",
		price = 40000000,
		incomePerSecond = 1300000,
		look = {
			body = { shape = "Ball", size = v3(2.6, 3.2, 2.4), color = rgb(40, 50, 80) },
			head = { shape = "Ball", size = v3(1.9, 1.8, 1.8), color = rgb(40, 50, 80) },
			snout = { color = rgb(255, 160, 40), length = 0.5 },
			legs = { count = 2, length = 0.3, color = rgb(255, 160, 40) },
			wings = rgb(40, 50, 80),
		},
	},
}
