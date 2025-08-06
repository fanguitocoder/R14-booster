-- R14 Booster Helper Addon
-- Main addon file with initialization and core functionality

local addonName, addon = ...
R14Booster = addon
R14Booster.version = "1.0.0"

-- Saved variables
R14BoosterDB = R14BoosterDB or {
    enabled = true,
    showWindow = true,
    autoShow = true,
    windowScale = 1.0,
    position = {x = 100, y = 100}
}

-- Local variables
local frame = nil
local isVisible = false
local updateTimer = 0
local UPDATE_INTERVAL = 0.1 -- Update every 100ms

-- Initialize addon
function R14Booster:Initialize()
    self:CreateMainFrame()
    self:RegisterEvents()
    self:Print("R14 Booster Helper v" .. self.version .. " loaded. Type /r14 for commands.")
end

-- Create main frame
function R14Booster:CreateMainFrame()
    frame = CreateFrame("Frame", "R14BoosterFrame", UIParent)
    frame:SetSize(400, 500)
    frame:SetPoint("TOPLEFT", R14BoosterDB.position.x, -R14BoosterDB.position.y)
    frame:SetScale(R14BoosterDB.windowScale)
    
    -- Make frame draggable
    frame:SetMovable(true)
    frame:EnableMouse(true)
    frame:RegisterForDrag("LeftButton")
    frame:SetScript("OnDragStart", frame.StartMoving)
    frame:SetScript("OnDragStop", function()
        frame:StopMovingOrSizing()
        local point, _, _, x, y = frame:GetPoint()
        R14BoosterDB.position = {x = x, y = y}
    end)
    
    -- Background
    local bg = frame:CreateTexture(nil, "BACKGROUND")
    bg:SetAllPoints()
    bg:SetColorTexture(0, 0, 0, 0.8)
    
    -- Border
    local border = frame:CreateTexture(nil, "BORDER")
    border:SetAllPoints()
    border:SetColorTexture(0.5, 0.5, 0.5, 1)
    
    -- Title
    local title = frame:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    title:SetPoint("TOP", frame, "TOP", 0, -10)
    title:SetText("R14 Booster Helper")
    title:SetTextColor(1, 1, 0)
    
    -- Close button
    local closeBtn = CreateFrame("Button", nil, frame, "UIPanelButtonTemplate")
    closeBtn:SetSize(20, 20)
    closeBtn:SetPoint("TOPRIGHT", frame, "TOPRIGHT", -5, -5)
    closeBtn:SetText("X")
    closeBtn:SetScript("OnClick", function() R14Booster:HideWindow() end)
    
    -- Toggle button
    local toggleBtn = CreateFrame("Button", nil, frame, "UIPanelButtonTemplate")
    toggleBtn:SetSize(80, 25)
    toggleBtn:SetPoint("TOPLEFT", frame, "TOPLEFT", 10, -10)
    toggleBtn:SetText("Toggle")
    toggleBtn:SetScript("OnClick", function() R14Booster:ToggleWindow() end)
    
    -- Create content area
    self:CreateContentArea()
    
    -- Set initial visibility
    if R14BoosterDB.showWindow then
        frame:Show()
        isVisible = true
    else
        frame:Hide()
        isVisible = false
    end
end

-- Create content area with scrollable text
function R14Booster:CreateContentArea()
    local scrollFrame = CreateFrame("ScrollFrame", "R14BoosterScrollFrame", frame, "UIPanelScrollFrameTemplate")
    scrollFrame:SetPoint("TOPLEFT", frame, "TOPLEFT", 10, -50)
    scrollFrame:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -30, 10)
    
    local content = CreateFrame("Frame", "R14BoosterContent", scrollFrame)
    content:SetSize(350, 1000) -- Tall enough to scroll
    
    local text = content:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    text:SetPoint("TOPLEFT", content, "TOPLEFT", 0, 0)
    text:SetJustifyH("LEFT")
    text:SetJustifyV("TOP")
    text:SetWidth(330)
    
    scrollFrame:SetScrollChild(content)
    self.contentText = text
end

-- Register events
function R14Booster:RegisterEvents()
    local eventFrame = CreateFrame("Frame")
    eventFrame:RegisterEvent("PLAYER_LOGIN")
    eventFrame:RegisterEvent("PLAYER_ENTERING_WORLD")
    eventFrame:RegisterEvent("PLAYER_TARGET_CHANGED")
    eventFrame:RegisterEvent("UNIT_HEALTH")
    eventFrame:RegisterEvent("UNIT_POWER_UPDATE")
    eventFrame:RegisterEvent("COMBAT_LOG_EVENT_UNFILTERED")
    eventFrame:RegisterEvent("PLAYER_REGEN_DISABLED")
    eventFrame:RegisterEvent("PLAYER_REGEN_ENABLED")
    eventFrame:RegisterEvent("ZONE_CHANGED")
    eventFrame:RegisterEvent("ZONE_CHANGED_NEW_AREA")
    eventFrame:RegisterEvent("BATTLEFIELDS_CLOSED")
    eventFrame:RegisterEvent("BATTLEFIELDS_SHOW")
    eventFrame:RegisterEvent("UPDATE_BATTLEFIELD_STATUS")
    
    eventFrame:SetScript("OnEvent", function(_, event, ...)
        self:OnEvent(event, ...)
    end)
    
    -- Update timer
    eventFrame:SetScript("OnUpdate", function(_, elapsed)
        updateTimer = updateTimer + elapsed
        if updateTimer >= UPDATE_INTERVAL then
            updateTimer = 0
            self:UpdateDisplay()
        end
    end)
end

-- Event handler
function R14Booster:OnEvent(event, ...)
    if event == "PLAYER_LOGIN" then
        self:Initialize()
    elseif event == "PLAYER_ENTERING_WORLD" then
        self:UpdateDisplay()
    elseif event == "PLAYER_TARGET_CHANGED" then
        self:UpdateDisplay()
    elseif event == "UNIT_HEALTH" or event == "UNIT_POWER_UPDATE" then
        self:UpdateDisplay()
    elseif event == "COMBAT_LOG_EVENT_UNFILTERED" then
        self:HandleCombatLog(CombatLogGetCurrentEventInfo())
    elseif event == "PLAYER_REGEN_DISABLED" or event == "PLAYER_REGEN_ENABLED" then
        self:UpdateDisplay()
    elseif event == "ZONE_CHANGED" or event == "ZONE_CHANGED_NEW_AREA" then
        self:UpdateDisplay()
    elseif event == "BATTLEFIELDS_CLOSED" or event == "BATTLEFIELDS_SHOW" or event == "UPDATE_BATTLEFIELD_STATUS" then
        self:UpdateDisplay()
    end
end

-- Handle combat log events
function R14Booster:HandleCombatLog(...)
    local timestamp, event, _, sourceGUID, sourceName, sourceFlags, sourceRaidFlags, destGUID, destName, destFlags, destRaidFlags = ...
    
    if event == "UNIT_DIED" and destGUID == UnitGUID("target") then
        self:UpdateDisplay()
    elseif event == "SPELL_CAST_SUCCESS" and sourceGUID == UnitGUID("player") then
        self:UpdateDisplay()
    end
end

-- Update display with current game state
function R14Booster:UpdateDisplay()
    if not frame or not isVisible then return end
    
    local info = self:GetGameStateInfo()
    self.contentText:SetText(info)
end

-- Get comprehensive game state information
function R14Booster:GetGameStateInfo()
    local info = {}
    
    -- Player information
    table.insert(info, "=== PLAYER INFO ===")
    local playerName = UnitName("player")
    local playerLevel = UnitLevel("player")
    local playerClass = select(2, UnitClass("player"))
    local playerHealth = UnitHealth("player")
    local playerMaxHealth = UnitHealthMax("player")
    local playerPower = UnitPower("player")
    local playerMaxPower = UnitPowerMax("player")
    local playerPowerType = UnitPowerType("player")
    
    table.insert(info, string.format("Name: %s (Level %d %s)", playerName, playerLevel, playerClass))
    table.insert(info, string.format("Health: %d/%d (%.1f%%)", playerHealth, playerMaxHealth, (playerHealth/playerMaxHealth)*100))
    
    local powerName = "Mana"
    if playerPowerType == 1 then powerName = "Rage"
    elseif playerPowerType == 2 then powerName = "Focus"
    elseif playerPowerType == 3 then powerName = "Energy"
    elseif playerPowerType == 4 then powerName = "Happiness"
    elseif playerPowerType == 6 then powerName = "Runic Power"
    end
    
    table.insert(info, string.format("%s: %d/%d", powerName, playerPower, playerMaxPower))
    
    -- Location information
    table.insert(info, "")
    table.insert(info, "=== LOCATION ===")
    local zoneName = GetZoneText()
    local subZoneName = GetSubZoneText()
    local mapName = GetMapName()
    local x, y = GetPlayerMapPosition("player")
    
    table.insert(info, string.format("Zone: %s", zoneName))
    if subZoneName and subZoneName ~= "" then
        table.insert(info, string.format("Subzone: %s", subZoneName))
    end
    table.insert(info, string.format("Map: %s", mapName))
    if x and y then
        table.insert(info, string.format("Position: %.1f, %.1f", x*100, y*100))
    end
    
    -- Target information
    table.insert(info, "")
    table.insert(info, "=== TARGET ===")
    if UnitExists("target") then
        local targetName = UnitName("target")
        local targetLevel = UnitLevel("target")
        local targetClass = select(2, UnitClass("target"))
        local targetHealth = UnitHealth("target")
        local targetMaxHealth = UnitHealthMax("target")
        local targetPower = UnitPower("target")
        local targetMaxPower = UnitPowerMax("target")
        local targetPowerType = UnitPowerType("target")
        local targetClassification = UnitClassification("target")
        local targetReaction = UnitReaction("player", "target")
        
        table.insert(info, string.format("Name: %s", targetName))
        if targetLevel > 0 then
            table.insert(info, string.format("Level: %d", targetLevel))
        end
        if targetClass then
            table.insert(info, string.format("Class: %s", targetClass))
        end
        table.insert(info, string.format("Health: %d/%d (%.1f%%)", targetHealth, targetMaxHealth, (targetHealth/targetMaxHealth)*100))
        
        local targetPowerName = "Mana"
        if targetPowerType == 1 then targetPowerName = "Rage"
        elseif targetPowerType == 2 then targetPowerName = "Focus"
        elseif targetPowerType == 3 then targetPowerName = "Energy"
        elseif targetPowerType == 4 then targetPowerName = "Happiness"
        elseif targetPowerType == 6 then targetPowerName = "Runic Power"
        end
        
        table.insert(info, string.format("%s: %d/%d", targetPowerName, targetPower, targetMaxPower))
        table.insert(info, string.format("Classification: %s", targetClassification or "Normal"))
        table.insert(info, string.format("Reaction: %s", self:GetReactionText(targetReaction)))
    else
        table.insert(info, "No target")
    end
    
    -- Combat information
    table.insert(info, "")
    table.insert(info, "=== COMBAT ===")
    local inCombat = UnitAffectingCombat("player")
    table.insert(info, string.format("In Combat: %s", inCombat and "Yes" or "No"))
    
    if UnitExists("target") then
        local targetInCombat = UnitAffectingCombat("target")
        table.insert(info, string.format("Target in Combat: %s", targetInCombat and "Yes" or "No"))
        
        -- Combat points (for rogues/druids)
        if playerClass == "ROGUE" or playerClass == "DRUID" then
            local comboPoints = GetComboPoints("player", "target")
            table.insert(info, string.format("Combo Points: %d", comboPoints))
        end
    end
    
    -- Battleground information
    table.insert(info, "")
    table.insert(info, "=== BATTLEGROUND ===")
    local bgName, bgInstanceID, bgMinPlayers, bgMaxPlayers, bgActive, bgCanJoin = GetBattlefieldStatus(1)
    if bgActive then
        table.insert(info, string.format("BG: %s", bgName))
        table.insert(info, string.format("Status: %s", self:GetBGStatusText(bgActive)))
        
        -- Get BG specific info
        local bgInfo = self:GetBattlegroundInfo()
        for _, line in ipairs(bgInfo) do
            table.insert(info, line)
        end
    else
        table.insert(info, "Not in battleground")
    end
    
    -- Group information
    table.insert(info, "")
    table.insert(info, "=== GROUP ===")
    local groupType = "Solo"
    if IsInRaid() then
        groupType = "Raid"
    elseif IsInGroup() then
        groupType = "Party"
    end
    
    table.insert(info, string.format("Group Type: %s", groupType))
    if IsInGroup() then
        local numGroupMembers = GetNumGroupMembers()
        table.insert(info, string.format("Group Size: %d", numGroupMembers))
    end
    
    -- Buffs and debuffs
    table.insert(info, "")
    table.insert(info, "=== BUFFS/DEBUFFS ===")
    local playerBuffs = self:GetUnitBuffs("player")
    if #playerBuffs > 0 then
        table.insert(info, "Player Buffs:")
        for i = 1, math.min(5, #playerBuffs) do
            table.insert(info, "  " .. playerBuffs[i])
        end
        if #playerBuffs > 5 then
            table.insert(info, string.format("  ... and %d more", #playerBuffs - 5))
        end
    end
    
    if UnitExists("target") then
        local targetDebuffs = self:GetUnitDebuffs("target")
        if #targetDebuffs > 0 then
            table.insert(info, "Target Debuffs:")
            for i = 1, math.min(5, #targetDebuffs) do
                table.insert(info, "  " .. targetDebuffs[i])
            end
            if #targetDebuffs > 5 then
                table.insert(info, string.format("  ... and %d more", #targetDebuffs - 5))
            end
        end
    end
    
    return table.concat(info, "\n")
end

-- Helper functions
function R14Booster:GetReactionText(reaction)
    if reaction >= 5 then return "Hated"
    elseif reaction >= 4 then return "Hostile"
    elseif reaction >= 3 then return "Unfriendly"
    elseif reaction >= 2 then return "Neutral"
    elseif reaction >= 1 then return "Friendly"
    else return "Honored" end
end

function R14Booster:GetBGStatusText(status)
    if status == 1 then return "Queued"
    elseif status == 2 then return "Confirm"
    elseif status == 3 then return "Active"
    else return "Unknown" end
end

function R14Booster:GetBattlegroundInfo()
    local info = {}
    
    -- Get BG specific info based on current zone
    local zoneName = GetZoneText()
    
    if zoneName == "Warsong Gulch" then
        local allianceScore = GetBattlefieldStatData(1, 1)
        local hordeScore = GetBattlefieldStatData(1, 2)
        table.insert(info, string.format("Alliance: %d", allianceScore or 0))
        table.insert(info, string.format("Horde: %d", hordeScore or 0))
    elseif zoneName == "Arathi Basin" then
        local allianceScore = GetBattlefieldStatData(1, 1)
        local hordeScore = GetBattlefieldStatData(1, 2)
        table.insert(info, string.format("Alliance: %d", allianceScore or 0))
        table.insert(info, string.format("Horde: %d", hordeScore or 0))
    elseif zoneName == "Alterac Valley" then
        local allianceScore = GetBattlefieldStatData(1, 1)
        local hordeScore = GetBattlefieldStatData(1, 2)
        table.insert(info, string.format("Alliance: %d", allianceScore or 0))
        table.insert(info, string.format("Horde: %d", hordeScore or 0))
    end
    
    return info
end

function R14Booster:GetUnitBuffs(unit)
    local buffs = {}
    local i = 1
    while true do
        local name, _, _, _, _, _, _, _, _, spellId = UnitBuff(unit, i)
        if not name then break end
        table.insert(buffs, string.format("%s (ID: %d)", name, spellId))
        i = i + 1
    end
    return buffs
end

function R14Booster:GetUnitDebuffs(unit)
    local debuffs = {}
    local i = 1
    while true do
        local name, _, _, _, _, _, _, _, _, spellId = UnitDebuff(unit, i)
        if not name then break end
        table.insert(debuffs, string.format("%s (ID: %d)", name, spellId))
        i = i + 1
    end
    return debuffs
end

-- Window management
function R14Booster:ShowWindow()
    if frame then
        frame:Show()
        isVisible = true
        R14BoosterDB.showWindow = true
    end
end

function R14Booster:HideWindow()
    if frame then
        frame:Hide()
        isVisible = false
        R14BoosterDB.showWindow = false
    end
end

function R14Booster:ToggleWindow()
    if isVisible then
        self:HideWindow()
    else
        self:ShowWindow()
    end
end

-- Slash commands
SLASH_R14BOOSTER1 = "/r14"
SLASH_R14BOOSTER2 = "/r14booster"
SlashCmdList["R14BOOSTER"] = function(msg)
    local command = string.lower(msg)
    
    if command == "show" or command == "" then
        R14Booster:ShowWindow()
        R14Booster:Print("R14 Booster Helper window shown.")
    elseif command == "hide" then
        R14Booster:HideWindow()
        R14Booster:Print("R14 Booster Helper window hidden.")
    elseif command == "toggle" then
        R14Booster:ToggleWindow()
        R14Booster:Print("R14 Booster Helper window toggled.")
    elseif command == "help" then
        R14Booster:Print("R14 Booster Helper commands:")
        R14Booster:Print("/r14 - Show window")
        R14Booster:Print("/r14 hide - Hide window")
        R14Booster:Print("/r14 toggle - Toggle window")
        R14Booster:Print("/r14 help - Show this help")
    else
        R14Booster:Print("Unknown command. Type /r14 help for available commands.")
    end
end

-- Utility function
function R14Booster:Print(msg)
    DEFAULT_CHAT_FRAME:AddMessage("|cFF00FF00[R14 Booster]|r " .. msg)
end 