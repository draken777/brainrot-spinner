--!strict
local rgb, v3 = Color3.fromRGB, Vector3.new

local SKIN = rgb(230, 190, 160)
local WATERMELON, WATERMELON_DARK = rgb(70, 170, 70), rgb(30, 90, 30)
local TIGER = rgb(240, 140, 40)

return {
	{
		id = "banh_mi_ram_ram",
		displayName = "Banh mi Ram Ram",
		price = 180,
		incomePerSecond = 6,
		look = {
			body = { shape = "Block", size = v3(4, 1.6, 2.2), color = rgb(225, 180, 110) },
			head = { shape = "Ball", size = v3(1.6, 1.6, 1.6), color = rgb(240, 240, 230) },
			legs = { count = 4, length = 1, color = rgb(240, 240, 230) },
			stripes = rgb(200, 40, 30),
			props = { horns = true },
		},
	},
	{
		id = "barontin_baronto",
		displayName = "Barontin Baronto",
		price = 240,
		incomePerSecond = 8,
		look = {
			body = { shape = "Ball", size = v3(2.6, 2.8, 2.4), color = rgb(170, 100, 50) },
			head = { shape = "Ball", size = v3(1.8, 1.8, 1.8), color = rgb(170, 100, 50) },
			ears = { color = rgb(190, 120, 60) },
			legs = { count = 2, length = 1, color = rgb(120, 70, 30) },
			tail = rgb(190, 120, 60),
		},
	},
	{
		id = "burger_hotspot",
		displayName = "Burger Hotspot",
		price = 300,
		incomePerSecond = 10,
		look = {
			body = { shape = "Cylinder", size = v3(3.2, 2.4, 3.2), color = rgb(215, 150, 70) },
			stripes = rgb(90, 50, 30),
			legs = { count = 2, length = 1.2, color = rgb(255, 220, 90), shoes = rgb(220, 50, 50) },
			props = { antenna = true },
		},
	},
	{
		id = "burrito_hotspot",
		displayName = "Burrito Hotspot",
		price = 390,
		incomePerSecond = 13,
		look = {
			body = { shape = "Cylinder", size = v3(2.4, 3.2, 2.4), color = rgb(235, 200, 140) },
			stripes = rgb(80, 160, 60),
			legs = { count = 2, length = 1, color = rgb(235, 200, 140), shoes = rgb(60, 60, 60) },
			props = { antenna = true },
		},
	},
	{
		id = "chimpanzini_capuchini",
		displayName = "Chimpanzini Capuchini",
		price = 510,
		incomePerSecond = 17,
		look = {
			body = { shape = "Ball", size = v3(2.4, 2.8, 2.2), color = rgb(110, 75, 50) },
			head = { shape = "Ball", size = v3(1.8, 1.8, 1.8), color = rgb(110, 75, 50) },
			snout = { color = rgb(220, 180, 150), length = 0.5 },
			ears = { color = rgb(220, 180, 150) },
			legs = { count = 2, length = 1, color = rgb(110, 75, 50) },
			props = { cup = true },
		},
	},
	{
		id = "garamaraman",
		displayName = "Garamaraman dan Madudungdung tak tuntung perkuntung",
		price = 660,
		incomePerSecond = 22,
		look = {
			body = { shape = "Cylinder", size = v3(2.6, 3, 2.6), color = rgb(240, 240, 250) },
			legs = { count = 2, length = 1, color = rgb(200, 200, 210) },
			props = { hat = rgb(200, 60, 60) },
		},
	},
	{
		id = "graipussi_medussi",
		displayName = "Graipussi Medussi",
		price = 870,
		incomePerSecond = 29,
		look = {
			body = { shape = "Ball", size = v3(3, 2.6, 3), color = rgb(120, 50, 150) },
			legs = { count = 6, length = 1.5, color = rgb(150, 80, 180) },
			props = { leaves = true },
		},
	},
	{
		id = "serpentini_toiletini",
		displayName = "Serpentini Toiletini",
		price = 1100,
		incomePerSecond = 38,
		look = {
			body = { shape = "Cylinder", size = v3(1.4, 3.4, 1.4), color = rgb(90, 160, 70) },
			head = { shape = "Ball", size = v3(1.6, 1.4, 1.6), color = rgb(90, 160, 70) },
			snout = { color = rgb(90, 160, 70), length = 0.6 },
			props = { toilet = true },
		},
	},
	{
		id = "spijuniro_golubiro",
		displayName = "Špijuniro Golubiro",
		price = 1500,
		incomePerSecond = 49,
		look = {
			body = { shape = "Ball", size = v3(2.4, 2.6, 2.6), color = rgb(140, 145, 160) },
			head = { shape = "Ball", size = v3(1.4, 1.4, 1.4), color = rgb(140, 145, 160) },
			snout = { color = rgb(240, 170, 60), length = 0.5 },
			wings = rgb(110, 115, 130),
			legs = { count = 2, length = 1, color = rgb(240, 170, 60) },
			props = { glasses = true },
		},
	},
	{
		id = "tigroligre_frutonni",
		displayName = "Tigroligre Frutonni",
		price = 1900,
		incomePerSecond = 63,
		look = {
			body = { shape = "Ball", size = v3(3, 3, 3), color = rgb(255, 140, 110) },
			ears = { color = TIGER },
			stripes = rgb(30, 30, 30),
			legs = { count = 4, length = 0.8, color = TIGER },
			tail = TIGER,
		},
	},
	{
		id = "tigrrullini_watermellini",
		displayName = "Tigrrullini Watermellini",
		price = 2400,
		incomePerSecond = 80,
		look = {
			body = { shape = "Ball", size = v3(3, 2.8, 3), color = WATERMELON },
			ears = { color = TIGER },
			stripes = WATERMELON_DARK,
			legs = { count = 4, length = 0.8, color = TIGER },
			tail = TIGER,
		},
	},
	{
		id = "tracotocutulo",
		displayName = "Tracotocutulo",
		price = 3000,
		incomePerSecond = 100,
		look = {
			body = {
				shape = "Block",
				size = v3(2, 3, 2),
				color = rgb(170, 170, 180),
				material = Enum.Material.Metal,
			},
			head = { shape = "Ball", size = v3(1.6, 1.6, 1.6), color = SKIN },
			legs = { count = 2, length = 1.2, color = rgb(90, 90, 100) },
			props = { antenna = true },
		},
	},
	{
		id = "tric_trac_baraboom",
		displayName = "Tric Trac Baraboom",
		price = 3900,
		incomePerSecond = 130,
		look = {
			body = { shape = "Cylinder", size = v3(1.6, 3.4, 1.6), color = rgb(70, 140, 60) },
			ears = { color = rgb(170, 100, 50) },
			tail = rgb(170, 100, 50),
			legs = { count = 2, length = 1.2, color = SKIN, shoes = SKIN },
		},
	},
	{
		id = "zibra_zubra_zibralini",
		displayName = "Zibra Zubra Zibralini",
		price = 5100,
		incomePerSecond = 170,
		look = {
			body = { shape = "Ball", size = v3(3, 2.6, 3), color = WATERMELON },
			head = { shape = "Block", size = v3(1.2, 1.6, 1.8), color = rgb(245, 245, 245) },
			snout = { color = rgb(40, 40, 40), length = 0.4 },
			ears = { color = rgb(245, 245, 245), long = true },
			stripes = rgb(245, 245, 245),
			legs = { count = 4, length = 1.8, color = rgb(245, 245, 245) },
		},
	},
}
