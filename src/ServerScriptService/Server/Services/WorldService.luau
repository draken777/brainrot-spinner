--!strict
-- Builds the shared world around the bases and market: lighting, ground, decorations and the
-- fence around the map.
local BoundaryBuilder = require(script.Parent.Parent.World.BoundaryBuilder)
local EnvironmentBuilder = require(script.Parent.Parent.World.EnvironmentBuilder)
local LightingSetup = require(script.Parent.Parent.World.LightingSetup)

local WorldService = {}

function WorldService.start()
	LightingSetup.apply()
	EnvironmentBuilder.build(workspace)
	BoundaryBuilder.build(workspace)
end

return WorldService
