-- R14 Booster Helper - Data Module
-- Handles game data collection and processing

local addonName, addon = ...

-- Data collection functions
R14Booster.Data = {}

-- Get player data
function R14Booster.Data:GetPlayerData()
    local data = {
        name = UnitName("player"),
        level = UnitLevel("player"),
        class = select(2, UnitClass("player")),
        race = select(2, UnitRace("player")),
        health = UnitHealth("player"),
        maxHealth = UnitHealthMax("player"),
        healthPercent = (UnitHealth("player") / UnitHealthMax("player")) * 100,
        power = UnitPower("player"),
        maxPower = UnitPowerMax("player"),
        powerType = UnitPowerType("player"),
        powerName = self:GetPowerTypeName(UnitPowerType("player")),
        inCombat = UnitAffectingCombat("player"),
        isDead = UnitIsDead("player"),
        isGhost = UnitIsGhost("player"),
        isAFK = UnitIsAFK("player"),
        isDND = UnitIsDND("player"),
        guid = UnitGUID("player")
    }
    
    -- Get player position
    local mapID = C_Map.GetBestMapForUnit("player")
    if mapID then
        local position = C_Map.GetPlayerMapPosition(mapID, "player")
        if position then
            data.position = {
                x = position.x,
                y = position.y,
                mapID = mapID
            }
        end
    end
    
    return data
end

-- Get target data
function R14Booster.Data:GetTargetData()
    if not UnitExists("target") then
        return nil
    end
    
    local data = {
        name = UnitName("target"),
        level = UnitLevel("target"),
        class = select(2, UnitClass("target")),
        race = select(2, UnitRace("target")),
        health = UnitHealth("target"),
        maxHealth = UnitHealthMax("target"),
        healthPercent = (UnitHealth("target") / UnitHealthMax("target")) * 100,
        power = UnitPower("target"),
        maxPower = UnitPowerMax("target"),
        powerType = UnitPowerType("target"),
        powerName = self:GetPowerTypeName(UnitPowerType("target")),
        classification = UnitClassification("target"),
        reaction = UnitReaction("player", "target"),
        reactionText = self:GetReactionText(UnitReaction("player", "target")),
        inCombat = UnitAffectingCombat("target"),
        isDead = UnitIsDead("target"),
        isPlayer = UnitIsPlayer("target"),
        isEnemy = UnitIsEnemy("player", "target"),
        isFriend = UnitIsFriend("player", "target"),
        isNeutral = UnitIsNeutral("player", "target"),
        guid = UnitGUID("target")
    }
    
    -- Get target position
    local mapID = C_Map.GetBestMapForUnit("target")
    if mapID then
        local position = C_Map.GetPlayerMapPosition(mapID, "target")
        if position then
            data.position = {
                x = position.x,
                y = position.y,
                mapID = mapID
            }
        end
    end
    
    return data
end

-- Get location data
function R14Booster.Data:GetLocationData()
    local data = {
        zone = GetZoneText(),
        subzone = GetSubZoneText(),
        map = GetMapName(),
        instance = IsInInstance(),
        instanceType = select(2, IsInInstance()),
        difficulty = GetDifficultyInfo(GetRaidDifficultyID()),
        isArena = IsArenaSkirmish(),
        isBattleground = IsInBattleground()
    }
    
    -- Get current map info
    local mapID = C_Map.GetBestMapForUnit("player")
    if mapID then
        data.mapID = mapID
        local mapInfo = C_Map.GetMapInfo(mapID)
        if mapInfo then
            data.mapName = mapInfo.name
            data.mapType = mapInfo.mapType
        end
    end
    
    return data
end

-- Get battleground data
function R14Booster.Data:GetBattlegroundData()
    local data = {
        inBattleground = IsInBattleground(),
        battlegroundName = nil,
        battlegroundStatus = nil,
        battlegroundScores = {},
        battlegroundObjectives = {}
    }
    
    if data.inBattleground then
        local bgName, bgInstanceID, bgMinPlayers, bgMaxPlayers, bgActive, bgCanJoin = GetBattlefieldStatus(1)
        data.battlegroundName = bgName
        data.battlegroundStatus = self:GetBGStatusText(bgActive)
        data.battlegroundInstanceID = bgInstanceID
        data.battlegroundMinPlayers = bgMinPlayers
        data.battlegroundMaxPlayers = bgMaxPlayers
        data.battlegroundActive = bgActive
        data.battlegroundCanJoin = bgCanJoin
        
        -- Get BG specific scores
        local zoneName = GetZoneText()
        if zoneName == "Warsong Gulch" then
            data.battlegroundScores = {
                alliance = GetBattlefieldStatData(1, 1) or 0,
                horde = GetBattlefieldStatData(1, 2) or 0
            }
        elseif zoneName == "Arathi Basin" then
            data.battlegroundScores = {
                alliance = GetBattlefieldStatData(1, 1) or 0,
                horde = GetBattlefieldStatData(1, 2) or 0
            }
        elseif zoneName == "Alterac Valley" then
            data.battlegroundScores = {
                alliance = GetBattlefieldStatData(1, 1) or 0,
                horde = GetBattlefieldStatData(1, 2) or 0
            }
        end
    end
    
    return data
end

-- Get group data
function R14Booster.Data:GetGroupData()
    local data = {
        inGroup = IsInGroup(),
        inRaid = IsInRaid(),
        groupType = "Solo",
        groupSize = 1,
        groupMembers = {},
        groupLeader = nil,
        groupLootMethod = nil,
        groupLootThreshold = nil
    }
    
    if data.inRaid then
        data.groupType = "Raid"
        data.groupSize = GetNumGroupMembers()
    elseif data.inGroup then
        data.groupType = "Party"
        data.groupSize = GetNumGroupMembers()
    end
    
    if data.inGroup then
        data.groupLeader = UnitName("party1") or UnitName("raid1")
        data.groupLootMethod = GetLootMethod()
        data.groupLootThreshold = GetLootThreshold()
        
        -- Get group members
        for i = 1, data.groupSize do
            local unit = data.inRaid and ("raid" .. i) or ("party" .. i)
            if UnitExists(unit) then
                table.insert(data.groupMembers, {
                    name = UnitName(unit),
                    class = select(2, UnitClass(unit)),
                    level = UnitLevel(unit),
                    health = UnitHealth(unit),
                    maxHealth = UnitHealthMax(unit),
                    healthPercent = (UnitHealth(unit) / UnitHealthMax(unit)) * 100,
                    isDead = UnitIsDead(unit),
                    isOffline = not UnitIsConnected(unit),
                    isLeader = UnitIsGroupLeader(unit),
                    isAssistant = UnitIsGroupAssistant(unit)
                })
            end
        end
    end
    
    return data
end

-- Get combat data
function R14Booster.Data:GetCombatData()
    local data = {
        inCombat = UnitAffectingCombat("player"),
        targetInCombat = UnitExists("target") and UnitAffectingCombat("target") or false,
        comboPoints = 0,
        spellCooldowns = {},
        itemCooldowns = {},
        buffs = {},
        debuffs = {}
    }
    
    -- Get combo points for rogues/druids
    if UnitExists("target") then
        data.comboPoints = GetComboPoints("player", "target")
    end
    
    -- Get player buffs
    local i = 1
    while true do
        local name, _, _, _, _, _, _, _, _, spellId = UnitBuff("player", i)
        if not name then break end
        table.insert(data.buffs, {
            name = name,
            spellId = spellId
        })
        i = i + 1
    end
    
    -- Get target debuffs
    if UnitExists("target") then
        local i = 1
        while true do
            local name, _, _, _, _, _, _, _, _, spellId = UnitDebuff("target", i)
            if not name then break end
            table.insert(data.debuffs, {
                name = name,
                spellId = spellId
            })
            i = i + 1
        end
    end
    
    return data
end

-- Get equipment data
function R14Booster.Data:GetEquipmentData()
    local data = {
        items = {},
        averageItemLevel = 0,
        totalSlots = 0
    }
    
    local slots = {
        "HeadSlot", "NeckSlot", "ShoulderSlot", "BackSlot", "ChestSlot",
        "WristSlot", "HandsSlot", "WaistSlot", "LegsSlot", "FeetSlot",
        "Finger0Slot", "Finger1Slot", "Trinket0Slot", "Trinket1Slot",
        "MainHandSlot", "SecondaryHandSlot", "RangedSlot"
    }
    
    for _, slot in ipairs(slots) do
        local itemID = GetInventoryItemID("player", GetInventorySlotInfo(slot))
        if itemID then
            local itemName, _, _, _, _, _, _, _, _, itemTexture = GetItemInfo(itemID)
            local itemLevel = GetDetailedItemLevelInfo(itemID)
            table.insert(data.items, {
                slot = slot,
                itemID = itemID,
                name = itemName,
                texture = itemTexture,
                itemLevel = itemLevel
            })
            data.totalSlots = data.totalSlots + 1
            data.averageItemLevel = data.averageItemLevel + (itemLevel or 0)
        end
    end
    
    if data.totalSlots > 0 then
        data.averageItemLevel = data.averageItemLevel / data.totalSlots
    end
    
    return data
end

-- Get all game data
function R14Booster.Data:GetAllGameData()
    return {
        timestamp = time(),
        player = self:GetPlayerData(),
        target = self:GetTargetData(),
        location = self:GetLocationData(),
        battleground = self:GetBattlegroundData(),
        group = self:GetGroupData(),
        combat = self:GetCombatData(),
        equipment = self:GetEquipmentData()
    }
end

-- Helper functions
function R14Booster.Data:GetPowerTypeName(powerType)
    local powerNames = {
        [0] = "Mana",
        [1] = "Rage",
        [2] = "Focus",
        [3] = "Energy",
        [4] = "Happiness",
        [6] = "Runic Power"
    }
    return powerNames[powerType] or "Unknown"
end

function R14Booster.Data:GetReactionText(reaction)
    if reaction >= 5 then return "Hated"
    elseif reaction >= 4 then return "Hostile"
    elseif reaction >= 3 then return "Unfriendly"
    elseif reaction >= 2 then return "Neutral"
    elseif reaction >= 1 then return "Friendly"
    else return "Honored" end
end

function R14Booster.Data:GetBGStatusText(status)
    if status == 1 then return "Queued"
    elseif status == 2 then return "Confirm"
    elseif status == 3 then return "Active"
    else return "Unknown" end
end

-- Data export functions
function R14Booster.Data:ExportAsJSON()
    local data = self:GetAllGameData()
    return self:TableToJSON(data)
end

function R14Booster.Data:TableToJSON(t)
    local json = "{"
    local first = true
    
    for k, v in pairs(t) do
        if not first then json = json .. "," end
        first = false
        
        if type(k) == "string" then
            json = json .. '"' .. k .. '":'
        else
            json = json .. k .. ":"
        end
        
        if type(v) == "table" then
            json = json .. self:TableToJSON(v)
        elseif type(v) == "string" then
            json = json .. '"' .. v .. '"'
        elseif type(v) == "boolean" then
            json = json .. (v and "true" or "false")
        else
            json = json .. tostring(v)
        end
    end
    
    json = json .. "}"
    return json
end 