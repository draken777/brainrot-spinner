--!strict
-- Minimal typed signal for module-to-module events.
export type Connection = {
	Disconnect: () -> (),
}

export type Signal<T...> = {
	Connect: (self: Signal<T...>, handler: (T...) -> ()) -> Connection,
	Fire: (self: Signal<T...>, T...) -> (),
}

local function new<T...>(): Signal<T...>
	local handlers: { [{}]: (T...) -> () } = {}
	local signal = {}

	function signal.Connect(_, handler: (T...) -> ()): Connection
		local key = {}
		handlers[key] = handler
		return {
			Disconnect = function()
				handlers[key] = nil
			end,
		}
	end

	function signal.Fire(_, ...: T...)
		for _, handler in handlers do
			task.spawn(handler, ...)
		end
	end

	return signal :: any
end

return { new = new }
