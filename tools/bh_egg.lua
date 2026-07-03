-- BizHawk: testa o modo cheteiro (Konami code na tela de idiomas).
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

log("inicio")
local ok, err = pcall(function()
    client.speedmode(400)
    run(180)
    -- codigo Konami
    press("Up") press("Up") press("Down") press("Down")
    press("Left") press("Right") press("Left") press("Right")
    press("B") press("A")
    run(60)  shot("01_egg")               -- tela do egg pos fade-in
    run(300)                              -- deixa o jingle tocar
    shot("02_egg_later")
    press("Start")                        -- sai do egg
    run(60)  shot("03_back_menu")
    -- navega ate o jogo
    for _ = 1, 45 do press("Start") run(12) end
    run(150)
    shot("04_game")
    -- segura A: turbo (e Chin invisivel)
    for i = 1, 180 do
        joypad.set({ A = true, Left = (i % 60 < 25) }, 1)
        emu.frameadvance()
    end
    shot("05_turbo")
    run(240)
    shot("06_immortal")                   -- continua vivo?
end)
if not ok then log("ERRO: " .. tostring(err)) end
log("FIM")
logf:close()
client.exit()
