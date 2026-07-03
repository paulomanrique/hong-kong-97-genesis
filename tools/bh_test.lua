-- BizHawk: walks the game flow taking screenshots at milestones.
-- Usage: EmuHawk.exe --lua=tools\bh_test.lua work\rom.gen
local base = "C:\\Users\\pmanr\\Code\\hong-kong-97-genesis\\work\\bh_"
local logf = io.open(base .. "log.txt", "w")

local function log(msg)
    logf:write(msg .. "\n")
    logf:flush()
    console.log(msg)
end

log("script started")

local function press(btn, frames)
    frames = frames or 2
    for _ = 1, frames do
        joypad.set({ [btn] = true }, 1)
        emu.frameadvance()
    end
    for _ = 1, 6 do emu.frameadvance() end
end

local function run(frames)
    for _ = 1, frames do emu.frameadvance() end
end

local function shot(name)
    client.screenshot(base .. name .. ".png")
    log("shot " .. name)
end

local ok, err = pcall(function()
    client.speedmode(800)

    run(180)          shot("01_langselect")
    press("Down")     press("Down")
    run(10)           shot("02_cursor")
    press("Start")    run(60)  shot("03_story1")
    press("Start")    run(60)  shot("04_story2")
    press("Start")    run(60)  shot("05_story3")
    press("Start")    run(90)  shot("06_intro1")
    press("Start")    run(90)  shot("07_intro2")
    press("Start")    run(90)  shot("08_intro3")
    press("Start")    run(90)  shot("09_intro4")
    press("Start")    run(90)  shot("10_intro5")
    press("Start")    run(90)  shot("11_game")
    for i = 1, 240 do
        joypad.set({ B = (i % 8 < 2), Left = (i % 60 < 20),
                     Right = (i % 60 >= 30 and i % 60 < 50) }, 1)
        emu.frameadvance()
    end
    shot("12_gameplay")
    run(600)
    shot("13_late")
end)

if not ok then
    log("ERROR: " .. tostring(err))
end
log("DONE")
logf:close()
client.exit()
