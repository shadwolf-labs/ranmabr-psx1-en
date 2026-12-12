-- nav.lua + memory dumps: YM_DUMPS = "name@frame,..."
local p = dofile(os.getenv("YM_PLANDIR") .. "/nav.lua")
for k in string.gmatch(os.getenv("YM_DUMPS") or "", "[^,]+") do
    local n, f = k:match("(%w+)@(%d+)")
    table.insert(p, 1, { frame = tonumber(f), dump = n })
end
return p
