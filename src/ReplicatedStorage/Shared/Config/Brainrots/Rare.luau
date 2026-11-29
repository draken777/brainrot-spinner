--!strict
local rgb, v3 = Color3.fromRGB, Vector3.new

local COCONUT = rgb(120, 80, 50)
local GRAY = rgb(150, 150, 160)

return {
	{
		id = "bananita_dolfinita",
		displayName = "Bananita Dolfinita",
		price = 6300,
		incomePerSecond = 210,
		look = {
			body = { shape = "Ball", size = v3(2.6, 2.2, 3.6), color = rgb(120, 170, 230) },
			snout = { color = rgb(120, 170, 230), length = 0.8 },
			fin = rgb(120, 170, 230),
			tail = rgb(120, 170, 230),
			stripes = rgb(255, 225, 60),
			legs = { count = 2, length = 1, color = rgb(255, 225, 60) },
		},
	},
	{
		id = "blueberrinni_octopussini",
		displayName = "Blueberrinni Octopussini",
		price = 8100,
		incomePerSecond = 270,
		look = {
			body = { shape = "Ball", size = v3(3, 3, 3), color = rgb(60, 80, 190) },
			legs = { count = 6, length = 1.4, color = rgb(150, 90, 200) },
			props = { leaves = rgb(40, 90, 50) },
		},
	},
	{
		id = "bobrini_cocosini",
		displayName = "Bobrini Cocosini",
		price = 10000,
		incomePerSecond = 340,
		look = {
			body = { shape = "Ball", size = v3(2.6, 2.6, 2.6), color = COCONUT },
			head = { shape = "Ball", size = v3(1.6, 1.6, 1.6), color = rgb(150, 100, 60) },
			snout = { color = rgb(250, 250, 240), length = 0.2 },
			ears = { color = rgb(150, 100, 60) },
			tail = rgb(90, 60, 40),
			legs = { count = 2, length = 0.8, color = rgb(150, 100, 60) },
		},
	},
	{
		id = "brri_brri_bicus",
		displayName = "Brri Brri Bicus Dicus Bombicus",
		price = 13000,
		incomePerSecond = 430,
		look = {
			body = { shape = "Ball", size = v3(2.4, 2.4, 2.4), color = rgb(220, 220, 210) },
			snout = { color = rgb(240, 160, 50), length = 0.5 },
			wings = rgb(200, 200, 190),
			legs = { count = 2, length = 1, color = rgb(240, 160, 50) },
			props = { helmet = rgb(200, 170, 60) },
		},
	},
	{
		id = "cocofanto_elefanto",
		displayName = "Cocofanto Elefanto",
		price = 16000,
		incomePerSecond = 530,
		look = {
			body = { shape = "Ball", size = v3(3.2, 3, 3.2), color = COCONUT },
			head = { shape = "Ball", size = v3(2, 2, 2), color = GRAY },
			snout = { color = GRAY, length = 1.6 },
			ears = { color = GRAY },
			legs = { count = 4, length = 1, color = GRAY },
		},
	},
	{
		id = "el_bobrito_de_kurvito",
		displayName = "El Bobrito de Kurvito",
		price = 20000,
		incomePerSecond = 660,
		look = {
			body = { shape = "Ball", size = v3(2.6, 2.8, 2.4), color = rgb(120, 30, 30) },
			head = { shape = "Ball", size = v3(1.7, 1.7, 1.7), color = rgb(140, 40, 40) },
			snout = { color = rgb(250, 250, 240), length = 0.2 },
			tail = rgb(60, 20, 20),
			legs = { count = 2, length = 1, color = rgb(80, 20, 20) },
			props = { horns = rgb(30, 30, 30) },
		},
	},
	{
		id = "frulli_frulla",
		displayName = "Frulli Frulla",
		price = 24000,
		incomePerSecond = 810,
		look = {
			body = { shape = "Ball", size = v3(2.4, 3, 2.4), color = rgb(30, 30, 40) },
			snout = { color = rgb(250, 160, 40), length = 0.5 },
			wings = rgb(255, 120, 60),
			legs = { count = 2, length = 0.6, color = rgb(250, 160, 40) },
			props = { glasses = true },
		},
	},
	{
		id = "gorillo_watermellondrillo",
		displayName = "Gorillo Watermellondrillo",
		price = 33000,
		incomePerSecond = 1100,
		look = {
			body = { shape = "Ball", size = v3(3.4, 3.2, 3), color = rgb(70, 170, 70) },
			stripes = rgb(30, 90, 30),
			head = { shape = "Ball", size = v3(2, 2, 2), color = rgb(60, 60, 60) },
			snout = { color = rgb(110, 110, 110), length = 0.5 },
			legs = { count = 2, length = 1.4, color = rgb(60, 60, 60) },
		},
	},
	{
		id = "orangutini_ananasini",
		displayName = "Orangutini Ananasini",
		price = 45000,
		incomePerSecond = 1500,
		look = {
			body = { shape = "Ball", size = v3(3, 3.2, 2.8), color = rgb(240, 200, 60) },
			head = { shape = "Ball", size = v3(1.8, 1.8, 1.8), color = rgb(200, 100, 40) },
			snout = { color = rgb(230, 170, 120), length = 0.4 },
			legs = { count = 2, length = 1.2, color = rgb(200, 100, 40) },
			props = { leaves = true },
		},
	},
	{
		id = "rhino_toasterino",
		displayName = "Rhino Toasterino",
		price = 60000,
		incomePerSecond = 2000,
		look = {
			body = {
				shape = "Block",
				size = v3(3, 2.4, 2.4),
				color = rgb(190, 190, 200),
				material = Enum.Material.Metal,
			},
			head = { shape = "Block", size = v3(1.6, 1.6, 1.8), color = rgb(130, 130, 140) },
			legs = { count = 4, length = 1, color = rgb(130, 130, 140) },
			props = { horn = true },
		},
	},
	{
		id = "talpa_di_ferro",
		displayName = "Talpa di Ferro",
		price = 81000,
		incomePerSecond = 2700,
		look = {
			body = {
				shape = "Ball",
				size = v3(3, 2.4, 3.4),
				color = rgb(110, 110, 120),
				material = Enum.Material.DiamondPlate,
			},
			snout = { color = rgb(240, 150, 160), length = 0.5 },
			legs = { count = 4, length = 0.6, color = rgb(60, 60, 70) },
			props = { horn = rgb(160, 160, 170) },
		},
	},
	{
		id = "u_din_din_dun",
		displayName = "U Din Din Din Din Dun Ma Din Din Din Dun",
		price = 110000,
		incomePerSecond = 3600,
		look = {
			body = { shape = "Block", size = v3(2.6, 3.4, 2), color = rgb(90, 60, 40) },
			head = { shape = "Ball", size = v3(1.8, 1.8, 1.8), color = rgb(120, 80, 50) },
			ears = { color = rgb(120, 80, 50) },
			legs = { count = 2, length = 1.4, color = rgb(90, 60, 40) },
		},
	},
}
