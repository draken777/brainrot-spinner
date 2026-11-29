--!strict
local rgb, v3 = Color3.fromRGB, Vector3.new

local SKIN = rgb(230, 190, 160)
local CACTUS = rgb(70, 150, 70)

return {
	{
		id = "girafa_celestre",
		displayName = "Girafa Celestre",
		price = 150000,
		incomePerSecond = 4900,
		look = {
			body = { shape = "Ball", size = v3(2.6, 2.4, 3), color = rgb(240, 200, 90) },
			head = { shape = "Block", size = v3(1, 1.3, 1.6), color = rgb(240, 200, 90) },
			neck = 1.8,
			stripes = rgb(160, 100, 40),
			ears = { color = rgb(160, 100, 40), long = true },
			legs = { count = 4, length = 2.2, color = rgb(240, 200, 90) },
			props = { helmet = rgb(180, 220, 255) },
		},
	},
	{
		id = "frigo_camello",
		displayName = "Frigo Camello",
		price = 200000,
		incomePerSecond = 6600,
		look = {
			body = { shape = "Block", size = v3(2.4, 3.4, 2.2), color = rgb(235, 240, 245) },
			head = { shape = "Block", size = v3(1.2, 1.4, 1.8), color = rgb(200, 160, 100) },
			neck = 1.2,
			legs = { count = 4, length = 1.8, color = rgb(200, 160, 100) },
		},
	},
	{
		id = "glorbo_fruttodrillo",
		displayName = "Glorbo Fruttodrillo",
		price = 270000,
		incomePerSecond = 8900,
		look = {
			body = { shape = "Ball", size = v3(3.6, 2.4, 3.2), color = rgb(70, 170, 70) },
			stripes = rgb(30, 90, 30),
			head = { shape = "Block", size = v3(1.6, 1.2, 2), color = rgb(60, 140, 60) },
			snout = { color = rgb(60, 140, 60), length = 1.6 },
			legs = { count = 4, length = 0.7, color = rgb(60, 140, 60) },
		},
	},
	{
		id = "trulimero_trulicina",
		displayName = "Trulimero Trulicina",
		price = 360000,
		incomePerSecond = 12000,
		look = {
			body = { shape = "Ball", size = v3(3, 2.2, 2.6), color = rgb(120, 160, 200) },
			ears = { color = rgb(130, 130, 140) },
			fin = rgb(90, 130, 170),
			tail = rgb(90, 130, 170),
			legs = { count = 2, length = 1.6, color = SKIN },
		},
	},
	{
		id = "bobritto_bandito",
		displayName = "Bobritto Bandito",
		price = 480000,
		incomePerSecond = 16000,
		look = {
			body = { shape = "Ball", size = v3(2.6, 2.8, 2.4), color = rgb(140, 90, 50) },
			head = { shape = "Ball", size = v3(1.7, 1.7, 1.7), color = rgb(140, 90, 50) },
			snout = { color = rgb(250, 250, 240), length = 0.2 },
			tail = rgb(90, 60, 40),
			legs = { count = 2, length = 1, color = rgb(140, 90, 50) },
			props = { hat = true, gun = true },
		},
	},
	{
		id = "il_cacto_hipopotamo",
		displayName = "Il Cacto Hipopotamo",
		price = 660000,
		incomePerSecond = 22000,
		look = {
			body = { shape = "Cylinder", size = v3(2.6, 3, 2.6), color = CACTUS },
			head = { shape = "Ball", size = v3(2, 1.6, 2), color = rgb(160, 150, 170) },
			snout = { color = rgb(180, 160, 180), length = 0.6 },
			legs = { count = 2, length = 1.2, color = CACTUS, shoes = rgb(140, 90, 50) },
			props = { spikes = true },
		},
	},
	{
		id = "ta_ta_ta_sahur",
		displayName = "Ta Ta Ta Ta Ta Ta Ta Ta Ta Ta Ta Sahur",
		price = 900000,
		incomePerSecond = 30000,
		look = {
			body = {
				shape = "Ball",
				size = v3(2.6, 2.4, 2.6),
				color = rgb(200, 200, 210),
				material = Enum.Material.Metal,
			},
			snout = { color = rgb(200, 200, 210), length = 1.2 },
			legs = { count = 2, length = 1.2, color = rgb(140, 90, 50) },
			props = { hat = rgb(170, 170, 180) },
		},
	},
	{
		id = "burbaloni_dogolini",
		displayName = "Burbaloni Dogolini",
		price = 1200000,
		incomePerSecond = 40000,
		look = {
			body = { shape = "Ball", size = v3(3, 2.4, 3), color = rgb(120, 80, 50) },
			head = { shape = "Ball", size = v3(1.8, 1.8, 1.8), color = rgb(230, 200, 150) },
			snout = { color = rgb(210, 170, 120), length = 0.5 },
			ears = { color = rgb(150, 100, 60), long = true },
		},
	},
	{
		id = "espressona_signora",
		displayName = "Espressona Signora",
		price = 1600000,
		incomePerSecond = 54000,
		look = {
			body = { shape = "Cylinder", size = v3(2, 2.6, 2), color = rgb(250, 250, 250) },
			legs = { count = 2, length = 1.6, color = SKIN, shoes = rgb(30, 30, 30) },
			props = { coffee = true, hat = rgb(40, 20, 20), tutu = rgb(60, 30, 30) },
		},
	},
}
