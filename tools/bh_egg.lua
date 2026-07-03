-- BizHawk: tests the cheat mode (Konami code on the TITLE SCREEN, which
-- is the 1st intro page, after the language menu + 3 stories).
local base = "C:\\Users\\pmanr\\Code\\hong-kong-97-genesis\\work\\egg_"
local logf = io.open(base .. "log.txt", "w")
local function log(m) logf:write(m .. "\n") logf:flush() end
local function press(btn)
    joypad.set({ [btn] = true }, 1)
    emu.frameadvance() emu.frameadvance()
    for _ = 1, 8 do emu.frameadvance() end
end
local function run(n) for _ = 1, n do emu.frameadvance() end end
local function shot(n) client.screenshot(base .. n .. ".png") log(n) end

log("start")
local ok, err = pcall(function()
    client.speedmode(400)
    run(180)
    press("Start")                        -- confirm language (ja)
    for _ = 1, 3 do run(40) press("Start") end   -- 3 stories
    run(80)  shot("00_title")             -- title screen with PRESS START
    -- Konami code on the title
    press("Up") press("Up") press("Down") press("Down")
    press("Left") press("Right") press("Left") press("Right")
    press("B") press("A")
    run(60)  shot("01_egg")
    run(300) shot("02_egg_later")
    press("Start")                        -- leave the egg -> back to title
    run(60)  shot("03_back_title")
    press("Start")                        -- advance from the title
    for _ = 1, 20 do press("Start") run(12) end  -- pages 2-5 -> game
    run(150) shot("04_game")
    for i = 1, 180 do
        joypad.set({ A = true, Left = (i % 60 < 25) }, 1)
        emu.frameadvance()
    end
    shot("05_turbo")
    run(240)
    shot("06_immortal")
end)
if not ok then log("ERROR: " .. tostring(err)) end
log("DONE")
logf:close()
client.exit()
