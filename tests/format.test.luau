-- Run with: lune run tests/format
local function fmt(n: number): string
	local S = { "", "K", "M" }
	local i = 1
	while n >= 1000 and i < #S do n /= 1000; i += 1 end
	return i == 1 and tostring(math.floor(n)) or string.format("%.1f%s", n, S[i])
end
assert(fmt(999) == "999")
assert(fmt(1500) == "1.5K")
assert(fmt(2300000) == "2.3M")
print("format tests passed")
