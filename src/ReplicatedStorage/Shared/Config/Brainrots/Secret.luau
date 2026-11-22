--!strict
local rgb, v3 = Color3.fromRGB, Vector3.new

local SHARK = rgb(70, 130, 200)

return {
	{
		id = "la_vaca_saturno_saturnita",
		displayName = "La Vaca Saturno Saturnita",
		price = 45000000,
		incomePerSecond = 1500000,
		look = {
			body = { shape = "Ball", size = v3(3.6, 3.6, 3.6), color = rgb(230, 180, 110) },
			head = { shape = "Block", size = v3(1.6, 1.4, 1.8), color = rgb(245, 245, 245) },
			snout = { color = rgb(240, 160, 170), length = 0.4 },
			ears = { color = rgb(40, 40, 40) },
			legs = { count = 2, length = 1, color = rgb(245, 245, 245), shoes = rgb(40, 40, 40) },
			props = { ring = true },
		},
	},
	{
		id = "tralalero_tralala",
		displayName = "Tralalero Tralala",
		price = 60000000,
		incomePerSecond = 2000000,
		look = {
			body = { shape = "Ball", size = v3(2.6, 2.6, 4.2), color = SHARK },
			snout = { color = SHARK, length = 0.8 },
			fin = SHARK,
			tail = SHARK,
			legs = { count = 3, length = 1.4, color = SHARK, shoes = rgb(245, 245, 245) },
		},
	},
}
