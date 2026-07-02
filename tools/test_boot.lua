-- teste de boot: roda N frames, tira screenshot e sai.
local base = "C:\\Users\\pmanr\\Code\\hong-kong-97-genesis\\work\\"
local frame = 0

emu.log("script carregado")

local function onFrame()
    frame = frame + 1
    if frame % 100 == 0 then
        emu.log("frame " .. frame)
    end
    if frame == 300 then
        local png = emu.takeScreenshot()
        local f = io.open(base .. "shot_boot.png", "wb")
        if f then
            f:write(png)
            f:close()
            emu.log("screenshot ok, " .. #png .. " bytes")
        else
            emu.log("io.open falhou")
        end
    end
    if frame >= 320 then
        emu.stop(0)
    end
end

emu.addEventCallback(onFrame, emu.eventType.endFrame)
