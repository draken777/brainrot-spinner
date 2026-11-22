--!strict
-- Tests the real Util/Format module (it has no Roblox dependencies, so Lune can load it).
-- Run with: lune run tests/format.test
local Format = require("../src/ReplicatedStorage/Shared/Util/Format")

local function check(actual: string, expected: string)
	assert(actual == expected, `expected {expected}, got {actual}`)
end

check(Format.formatNumber(0), "0")
check(Format.formatNumber(999), "999")
check(Format.formatNumber(1500), "1.5K")
check(Format.formatNumber(2300000), "2.3M")
check(Format.money(1.1e18), "$1.1Qi")
check(Format.money(3.6e17), "$360.0Qa")
check(Format.money(1e20), "$100.0Qi")
check(Format.money(2.5e33), "$2.5Dc")
check(Format.money(1e63), "$1.0Vg")
check(Format.duration(59), "0:59")
check(Format.duration(3725), "1h 02m")
print("format tests passed")
