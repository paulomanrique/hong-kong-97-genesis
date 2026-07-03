-- BizHawk: tests the boss (build with BOSS_KILLS=0: boss on the 1st spawn).
local base = "C:\\Users\\pmanr\\Code\\hong-kong-97-genesis\\work\\boss_"
local logf = io.open(base .. "log.txt", "w")
local function log(m) logf:write(m .. "\n") logf:flush() end
local function press(btn)
    joypad.set({ [btn] = true }, 1)
    emu.frameadvance() emu.frameadvance()
    for _ = 1, 6 do emu.frameadvance() end
end
local function run(n) for _ = 1, n do emu.frameadvance() end end
local function shot(n) client.screenshot(base .. n .. ".png") log(n) end

log("start")
local ok, err = pcall(function()
    client.speedmode(800)
    run(180)
    -- Start spam gets through menu + 3 stories + 5 intros (fades eat
    -- input, so press in a loop)
    for _ = 1, 45 do press("Start") run(12) end
    run(150)                                 -- game fade-in
    shot("01_flash")                         -- spawnDelay 60 + appearance
    run(30)  shot("02_appear")
    run(60)  shot("03_descend")
    -- flee and shoot the boss
    for i = 1, 600 do
        joypad.set({ B = (i % 6 < 2),
                     Left = (i % 100 < 40), Right = (i % 100 >= 50) }, 1)
        emu.frameadvance()
        if i == 200 then shot("04_fight") end
        if i == 400 then shot("05_fight2") end
    end
    shot("06_after")
end)
if not ok then log("ERROR: " .. tostring(err)) end
log("DONE")
logf:close()
client.exit()
