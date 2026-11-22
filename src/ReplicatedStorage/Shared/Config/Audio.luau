--!strict
-- Music and sound effects. All are free Roblox-licensed audio from the Creator Store.
return table.freeze({
	-- Background music, played in a shuffled loop.
	Music = table.freeze({
		"rbxassetid://1840383344", -- Positive Attitude (APM)
		"rbxassetid://1842419252", -- Easy Go (APM)
		"rbxassetid://1841556181", -- Get Up Let's Go (APM)
		"rbxassetid://128833114553990", -- Funny And Cute Cooking Show
	}),
	MusicVolume = 0.25,

	Sfx = table.freeze({
		click = "rbxasset://sounds/button.wav",
		purchase = "rbxasset://sounds/electronicpingshort.wav",
		reward = "rbxasset://sounds/electronicpingshort.wav",
		error = "rbxasset://sounds/clickfast.wav",
		roll = "rbxassetid://9114073627", -- dice rolling on pavement
		bigWin = "rbxassetid://9045295141", -- short brass jingle for rare rolls
	}),
})
