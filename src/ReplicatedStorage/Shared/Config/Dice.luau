--!strict
-- Dice sold at the Dice Shop. Each dice holds a small pool of brainrots; rolling it picks a
-- rarity by weight, then a random brainrot of that rarity from the pool. The Rebirth Dice at the
-- end can only be bought after enough rebirths, and hold the fused Divine brainrots.
local Rarities = require(script.Parent.Rarities)

export type DiceDef = {
	id: string,
	displayName: string,
	rarity: Rarities.Rarity, -- the dice's own tier, for its label and color
	price: number,
	color: Color3,
	image: string, -- dice picture (uploaded from assets/dice), for the shop and the hotbar
	weights: { [Rarities.Rarity]: number }, -- percent chance per rarity
	pool: { string }, -- brainrot ids inside this dice
	rebirth: number?, -- Rebirth Dice: the rebirth needed to buy it
}

local list: { DiceDef } = {
	{
		id = "wooden",
		displayName = "Wooden Dice",
		rarity = "Common",
		price = 500,
		color = Color3.fromRGB(200, 160, 110),
		image = "rbxassetid://105027896063052",
		weights = { Common = 100 },
		pool = { "banh_mi_ram_ram", "barontin_baronto", "burger_hotspot", "burrito_hotspot" },
	},
	{
		id = "stone",
		displayName = "Stone Dice",
		rarity = "Common",
		price = 1200,
		color = Color3.fromRGB(150, 150, 155),
		image = "rbxassetid://85974032427544",
		weights = { Common = 100 },
		pool = { "banh_mi_ram_ram", "barontin_baronto", "burger_hotspot", "burrito_hotspot", "chimpanzini_capuchini", "garamaraman" },
	},
	{
		id = "leaf",
		displayName = "Leaf Dice",
		rarity = "Common",
		price = 2800,
		color = Color3.fromRGB(90, 190, 80),
		image = "rbxassetid://130131995683195",
		weights = { Common = 100 },
		pool = { "burger_hotspot", "burrito_hotspot", "chimpanzini_capuchini", "garamaraman", "graipussi_medussi", "serpentini_toiletini", "spijuniro_golubiro" },
	},
	{
		id = "lava",
		displayName = "Lava Dice",
		rarity = "Common",
		price = 6600,
		color = Color3.fromRGB(255, 100, 40),
		image = "rbxassetid://110948327017639",
		weights = { Common = 100 },
		pool = { "chimpanzini_capuchini", "garamaraman", "graipussi_medussi", "serpentini_toiletini", "spijuniro_golubiro", "tigroligre_frutonni", "tigrrullini_watermellini" },
	},
	{
		id = "ocean",
		displayName = "Ocean Dice",
		rarity = "Common",
		price = 16000,
		color = Color3.fromRGB(60, 170, 255),
		image = "rbxassetid://130132659760955",
		weights = { Common = 100 },
		pool = { "serpentini_toiletini", "spijuniro_golubiro", "tigroligre_frutonni", "tigrrullini_watermellini", "tracotocutulo", "tric_trac_baraboom", "zibra_zubra_zibralini" },
	},
	{
		id = "candy",
		displayName = "Candy Dice",
		rarity = "Common",
		price = 37000,
		color = Color3.fromRGB(255, 140, 200),
		image = "rbxassetid://119560607871650",
		weights = { Common = 85, Rare = 15 },
		pool = { "tigroligre_frutonni", "tigrrullini_watermellini", "tracotocutulo", "tric_trac_baraboom", "zibra_zubra_zibralini", "bananita_dolfinita", "blueberrinni_octopussini" },
	},
	{
		id = "thunder",
		displayName = "Thunder Dice",
		rarity = "Rare",
		price = 86000,
		color = Color3.fromRGB(255, 220, 50),
		image = "rbxassetid://130508972019783",
		weights = { Common = 85, Rare = 15 },
		pool = { "tric_trac_baraboom", "zibra_zubra_zibralini", "bananita_dolfinita", "blueberrinni_octopussini", "bobrini_cocosini", "brri_brri_bicus", "cocofanto_elefanto" },
	},
	{
		id = "toxic",
		displayName = "Toxic Dice",
		rarity = "Rare",
		price = 200000,
		color = Color3.fromRGB(140, 255, 60),
		image = "rbxassetid://93136864281838",
		weights = { Rare = 100 },
		pool = { "bananita_dolfinita", "blueberrinni_octopussini", "bobrini_cocosini", "brri_brri_bicus", "cocofanto_elefanto", "el_bobrito_de_kurvito", "frulli_frulla" },
	},
	{
		id = "frost",
		displayName = "Frost Dice",
		rarity = "Rare",
		price = 480000,
		color = Color3.fromRGB(190, 235, 255),
		image = "rbxassetid://136074867519417",
		weights = { Rare = 100 },
		pool = { "bobrini_cocosini", "brri_brri_bicus", "cocofanto_elefanto", "el_bobrito_de_kurvito", "frulli_frulla", "gorillo_watermellondrillo", "orangutini_ananasini" },
	},
	{
		id = "crystal",
		displayName = "Crystal Dice",
		rarity = "Rare",
		price = 1100000,
		color = Color3.fromRGB(120, 230, 230),
		image = "rbxassetid://77832085494128",
		weights = { Rare = 100 },
		pool = { "el_bobrito_de_kurvito", "frulli_frulla", "gorillo_watermellondrillo", "orangutini_ananasini", "rhino_toasterino", "talpa_di_ferro", "u_din_din_dun" },
	},
	{
		id = "magma",
		displayName = "Magma Dice",
		rarity = "Rare",
		price = 2700000,
		color = Color3.fromRGB(200, 40, 40),
		image = "rbxassetid://112234269597531",
		weights = { Rare = 85, Epic = 15 },
		pool = { "gorillo_watermellondrillo", "orangutini_ananasini", "rhino_toasterino", "talpa_di_ferro", "u_din_din_dun", "girafa_celestre", "frigo_camello" },
	},
	{
		id = "shadow",
		displayName = "Shadow Dice",
		rarity = "Epic",
		price = 6300000,
		color = Color3.fromRGB(70, 50, 90),
		image = "rbxassetid://86138398852490",
		weights = { Rare = 85, Epic = 15 },
		pool = { "talpa_di_ferro", "u_din_din_dun", "girafa_celestre", "frigo_camello", "glorbo_fruttodrillo", "trulimero_trulicina", "bobritto_bandito" },
	},
	{
		id = "golden",
		displayName = "Golden Dice",
		rarity = "Epic",
		price = 15000000,
		color = Color3.fromRGB(255, 195, 40),
		image = "rbxassetid://98811464418066",
		weights = { Epic = 100 },
		pool = { "girafa_celestre", "frigo_camello", "glorbo_fruttodrillo", "trulimero_trulicina", "bobritto_bandito", "il_cacto_hipopotamo", "ta_ta_ta_sahur" },
	},
	{
		id = "neon",
		displayName = "Neon Dice",
		rarity = "Epic",
		price = 35000000,
		color = Color3.fromRGB(255, 60, 220),
		image = "rbxassetid://121590449781490",
		weights = { Epic = 100 },
		pool = { "glorbo_fruttodrillo", "trulimero_trulicina", "bobritto_bandito", "il_cacto_hipopotamo", "ta_ta_ta_sahur", "burbaloni_dogolini", "espressona_signora" },
	},
	{
		id = "galaxy",
		displayName = "Galaxy Dice",
		rarity = "Epic",
		price = 83000000,
		color = Color3.fromRGB(90, 70, 200),
		image = "rbxassetid://126094497844222",
		weights = { Epic = 85, Legendary = 15 },
		pool = { "il_cacto_hipopotamo", "ta_ta_ta_sahur", "burbaloni_dogolini", "espressona_signora", "chimpanzini_bananini", "lirili_larila", "bombombini_gusini" },
	},
	{
		id = "cosmic",
		displayName = "Cosmic Dice",
		rarity = "Legendary",
		price = 200000000,
		color = Color3.fromRGB(170, 80, 255),
		image = "rbxassetid://99688546267786",
		weights = { Epic = 85, Legendary = 15 },
		pool = { "burbaloni_dogolini", "espressona_signora", "chimpanzini_bananini", "lirili_larila", "bombombini_gusini", "cappuccino_assassino", "trippi_troppi" },
	},
	{
		id = "void",
		displayName = "Void Dice",
		rarity = "Legendary",
		price = 460000000,
		color = Color3.fromRGB(25, 20, 35),
		image = "rbxassetid://73044512701880",
		weights = { Legendary = 85, Mythic = 15 },
		pool = { "lirili_larila", "bombombini_gusini", "cappuccino_assassino", "trippi_troppi", "boneca_ambalabu", "ballerina_cappuccina", "brr_brr_patapim" },
	},
	{
		id = "diamond",
		displayName = "Diamond Dice",
		rarity = "Mythic",
		price = 1100000000,
		color = Color3.fromRGB(200, 250, 255),
		image = "rbxassetid://105889383858486",
		weights = { Legendary = 85, Mythic = 15 },
		pool = { "cappuccino_assassino", "trippi_troppi", "boneca_ambalabu", "ballerina_cappuccina", "brr_brr_patapim", "bombardino_crocodilo", "tung_tung_tung_sahur" },
	},
	{
		id = "celestial",
		displayName = "Celestial Dice",
		rarity = "Mythic",
		price = 2600000000,
		color = Color3.fromRGB(255, 245, 190),
		image = "rbxassetid://87450146829480",
		weights = { Mythic = 85, Secret = 15 },
		pool = { "ballerina_cappuccina", "brr_brr_patapim", "bombardino_crocodilo", "tung_tung_tung_sahur", "la_vaca_saturno_saturnita", "tralalero_tralala" },
	},
	{
		id = "infinity",
		displayName = "Infinity Dice",
		rarity = "Secret",
		price = 6100000000,
		color = Color3.fromRGB(255, 255, 255),
		image = "rbxassetid://72850198713967",
		weights = { Mythic = 60, Secret = 40 },
		pool = { "brr_brr_patapim", "bombardino_crocodilo", "tung_tung_tung_sahur", "la_vaca_saturno_saturnita", "tralalero_tralala" },
	},
	-- Rebirth Dice: one opens every 2 rebirths, each with stronger Divine brainrots.
	{
		id = "phoenix",
		displayName = "Phoenix Dice",
		rarity = "Divine",
		price = 5000000000,
		color = Color3.fromRGB(255, 120, 40),
		image = "rbxassetid://75307212344477",
		weights = { Secret = 70, Divine = 30 },
		pool = { "la_vaca_saturno_saturnita", "tralalero_tralala", "bombardino_sahur", "cappuccina_patapim" },
		rebirth = 2,
	},
	{
		id = "dragon",
		displayName = "Dragon Dice",
		rarity = "Divine",
		price = 30000000000,
		color = Color3.fromRGB(40, 200, 120),
		image = "rbxassetid://122095059449615",
		weights = { Divine = 100 },
		pool = { "bombardino_sahur", "cappuccina_patapim", "tralalero_crocodilo", "vaca_ballerina" },
		rebirth = 4,
	},
	{
		id = "titan",
		displayName = "Titan Dice",
		rarity = "Divine",
		price = 300000000000,
		color = Color3.fromRGB(120, 130, 170),
		image = "rbxassetid://116648649210102",
		weights = { Divine = 100 },
		pool = { "tralalero_crocodilo", "vaca_ballerina", "lirili_assassino", "trippi_ambalabu" },
		rebirth = 6,
	},
	{
		id = "omega",
		displayName = "Omega Dice",
		rarity = "Divine",
		price = 3000000000000,
		color = Color3.fromRGB(255, 40, 90),
		image = "rbxassetid://127642400590185",
		weights = { Divine = 100 },
		pool = { "lirili_assassino", "trippi_ambalabu", "bombombini_patapim", "chimpanzini_tralala" },
		rebirth = 8,
	},
	{
		id = "eternal",
		displayName = "Eternal Dice",
		rarity = "Divine",
		price = 25000000000000,
		color = Color3.fromRGB(100, 220, 255),
		image = "rbxassetid://85074613391258",
		weights = { Divine = 100 },
		pool = { "bombombini_patapim", "chimpanzini_tralala", "saturno_sahur", "crocodilo_assassino" },
		rebirth = 10,
	},
	{
		id = "godly",
		displayName = "Godly Dice",
		rarity = "Divine",
		price = 200000000000000,
		color = Color3.fromRGB(255, 215, 60),
		image = "rbxassetid://86589017060609",
		weights = { Divine = 100 },
		pool = { "saturno_sahur", "crocodilo_assassino", "tung_tralala_supreme", "vaca_bombardino" },
		rebirth = 12,
	},
}

local byId: { [string]: DiceDef } = {}
for _, def in list do
	byId[def.id] = def
end

-- Rarities a dice can give, most common first.
local function raritiesOf(def: DiceDef): { Rarities.Rarity }
	local result: { Rarities.Rarity } = {}
	for rarity in def.weights do
		table.insert(result, rarity)
	end
	table.sort(result, function(a, b)
		return Rarities[a].order < Rarities[b].order
	end)
	return result
end

return {
	list = list,
	byId = byId,
	raritiesOf = raritiesOf,
}
