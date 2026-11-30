--!strict
-- THE UI LOOK, IN ONE PLACE. Change a value here, press Play, and see it.
--
-- Colors: Color3.fromRGB(red, green, blue), each 0 to 255.
-- Positions: UDim2.new(xScale, xPixels, yScale, yPixels).
--   xScale/yScale go from 0 (left/top edge) to 1 (right/bottom edge).
--   xPixels/yPixels then move it that many pixels (minus = left/up).
-- Sizes: UDim2.fromOffset(width, height) in pixels, for a 720-pixel-tall screen. Everything is
--   scaled up or down for other screens (see Scale).
-- AnchorPoint: which point of the thing sits at its Position. (0, 0) = its top left corner,
--   (1, 1) = its bottom right, (0.5, 0.5) = its middle.

return table.freeze({
	-- Colors used all over the menus and buttons.
	Colors = table.freeze({
		Background = Color3.fromRGB(28, 22, 48), -- behind the cash and gems
		Panel = Color3.fromRGB(44, 34, 74), -- menu windows
		Card = Color3.fromRGB(62, 50, 100), -- rows inside menus
		Accent = Color3.fromRGB(255, 90, 170),
		Green = Color3.fromRGB(70, 200, 110),
		Blue = Color3.fromRGB(80, 150, 255),
		Yellow = Color3.fromRGB(255, 200, 60), -- cash text
		Purple = Color3.fromRGB(160, 100, 255),
		Teal = Color3.fromRGB(40, 190, 180),
		Red = Color3.fromRGB(230, 70, 80),
		Disabled = Color3.fromRGB(90, 85, 110), -- buttons you can't use yet
		Text = Color3.new(1, 1, 1),
		Muted = Color3.fromRGB(190, 180, 220), -- small grey hint text
		Robux = Color3.fromRGB(40, 170, 80), -- the Robux button and shop
		Cash = Color3.fromRGB(110, 255, 80), -- the big cash number
		Outline = Color3.fromRGB(20, 10, 35), -- the thick dark edge around buttons and big text
	}),
	Font = Enum.Font.FredokaOne,

	-- How buttons look: thick dark border, rounded corners, outlined text.
	Buttons = table.freeze({
		Outline = 4, -- border thickness in pixels
		Corner = 14, -- corner roundness in pixels
		TextOutline = 2, -- outline around icon button text, in pixels
	}),

	-- Everything below is drawn for a screen 720 pixels tall, then scaled, but never smaller than
	-- Min or bigger than Max (so it stays readable on phones and not huge on big monitors).
	Scale = table.freeze({ Min = 0.65, Max = 1.2 }),

	-- Shop and Base buttons, with the income and rebirth line under them.
	TopBar = table.freeze({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 6),
		-- Shop, Base and Fusion. 3 x 130 + 2 x 8 = 406 wide, which stays clear of the free gift
		-- button on the smallest phones (640 x 360 at the 0.65 minimum scale).
		ButtonSize = UDim2.fromOffset(130, 46),
		Padding = 8,
	}),

	-- Cash and gems.
	Money = table.freeze({
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 10, 1, -10), -- bottom left
		CashSize = UDim2.fromOffset(300, 64), -- the cash number has no box, just big outlined text
		CashTextSize = 60,
		GemsSize = UDim2.fromOffset(160, 36),
		GemsTextSize = 30,
		GemsIconScale = 1.75, -- the gem picture next to the number
	}),

	-- The block of menu buttons in the top left (Inventory, Upgrades, Rebirth, Index).
	Menu = table.freeze({
		AnchorPoint = Vector2.new(0, 0),
		Position = UDim2.new(0, 10, 0, 8),
		ButtonSize = UDim2.fromOffset(84, 84),
		Gap = 8,
		Columns = 2,
	}),

	-- Settings gear and Rewards box, top right. The free gift button sits left of the gear.
	Corner = table.freeze({
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -6, 0, 6), -- from the screen's top right edge
		ButtonSize = 70,
	}),

	-- The Robux button, at the bottom of the top right column (inside the corner block, so it
	-- scales with it and never overlaps the buttons above). Centered under the 70 pixel buttons.
	Robux = table.freeze({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(1, -35, 0, 236),
		Size = UDim2.fromOffset(88, 88),
	}),

	-- The glowing Robux product cards, bottom right, side by side. They change to the next passes
	-- every SwapSeconds. Size is one card.
	ProductCard = table.freeze({
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -16, 1, -16),
		Size = UDim2.fromOffset(150, 150),
		Count = 2,
		Gap = 6,
		SwapSeconds = 10,
	}),

	-- All multipliers (cash and luck, and what they're made of), top right under the free gift
	-- button. (Bottom left was tried too, but it covered the menu buttons on small screens.)
	-- Inside the top right corner block: left of the button column, under the free gift button.
	Multipliers = table.freeze({
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -80, 0, 70),
		Width = 150,
		LineHeight = 15, -- the Cash and Luck lines; the parts under them are a bit smaller
		Scale = 1.17, -- the whole box drawn this much bigger (175 wide, a bit less than the free gift button)
	}),

	-- The luck event banner: under the multipliers box, left of the Robux button.
	Event = table.freeze({
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -86, 0, 290),
	}),

	-- The Inventory window: wider than the other menus, with a blue header.
	Inventory = table.freeze({
		MaxSize = Vector2.new(780, 480),
		-- Higher than other menus, so the hotbar at the bottom never covers Sell and the other buttons.
		Position = UDim2.fromScale(0.5, 0.41),
		Size = UDim2.fromScale(0.86, 0.68),
		Columns = 6, -- cards per row
		HeaderColor = Color3.fromRGB(70, 130, 240),
	}),

	-- Messages like "Collected $500!", stacked under the Shop/Base buttons and the income line
	-- (Position is inside the top HUD block).
	Toasts = table.freeze({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 86),
	}),

	-- Menu windows (Inventory, Rewards, ...).
	-- High enough that the hotbar at the bottom never covers a menu's last buttons.
	Panel = table.freeze({
		Position = UDim2.fromScale(0.5, 0.43),
		Size = UDim2.fromScale(0.56, 0.6),
		MaxSize = Vector2.new(500, 400),
	}),
})
