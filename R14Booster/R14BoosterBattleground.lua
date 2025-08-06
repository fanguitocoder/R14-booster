-- R14 Booster Helper - Battleground Module
-- Handles battleground-specific data and events

local addonName, addon = ...

-- Battleground tracking
R14Booster.Battleground = {
    inBattleground = false,
    battlegroundName = nil,
    battlegroundStartTime = 0,
    battlegroundEndTime = 0,
    objectives = {},
    scores = {},
    players = {},
    events = {}
}

-- Initialize battleground tracking
function R14Booster.Battleground:Initialize()
    self:RegisterBattlegroundEvents()
end

-- Register battleground events
function R14Booster.Battleground:RegisterBattlegroundEvents()
    local eventFrame = CreateFrame("Frame")
    eventFrame:RegisterEvent("PLAYER_ENTERING_WORLD")
    eventFrame:RegisterEvent("ZONE_CHANGED")
    eventFrame:RegisterEvent("ZONE_CHANGED_NEW_AREA")
    eventFrame:RegisterEvent("BATTLEFIELDS_CLOSED")
    eventFrame:RegisterEvent("BATTLEFIELDS_SHOW")
    eventFrame:RegisterEvent("UPDATE_BATTLEFIELD_STATUS")
    eventFrame:RegisterEvent("ARENA_OPPONENT_UPDATE")
    eventFrame:RegisterEvent("ARENA_MATCH_START")
    eventFrame:RegisterEvent("ARENA_MATCH_END")
    
    eventFrame:SetScript("OnEvent", function(_, event, ...)
        self:OnBattlegroundEvent(event, ...)
    end)
end

-- Handle battleground events
function R14Booster.Battleground:OnBattlegroundEvent(event, ...)
    if event == "PLAYER_ENTERING_WORLD" or event == "ZONE_CHANGED" or event == "ZONE_CHANGED_NEW_AREA" then
        self:CheckBattlegroundStatus()
    elseif event == "BATTLEFIELDS_CLOSED" then
        self:OnBattlegroundEnd()
    elseif event == "BATTLEFIELDS_SHOW" then
        self:OnBattlegroundStart()
    elseif event == "UPDATE_BATTLEFIELD_STATUS" then
        self:UpdateBattlegroundStatus()
    elseif event == "ARENA_OPPONENT_UPDATE" then
        self:UpdateArenaOpponents()
    elseif event == "ARENA_MATCH_START" then
        self:OnArenaMatchStart()
    elseif event == "ARENA_MATCH_END" then
        self:OnArenaMatchEnd()
    end
end

-- Check battleground status
function R14Booster.Battleground:CheckBattlegroundStatus()
    local inBG = IsInBattleground()
    local zoneName = GetZoneText()
    
    if inBG and not self.inBattleground then
        self:OnBattlegroundStart()
    elseif not inBG and self.inBattleground then
        self:OnBattlegroundEnd()
    end
    
    -- Update battleground name
    if inBG then
        self.battlegroundName = zoneName
    end
end

-- Battleground start
function R14Booster.Battleground:OnBattlegroundStart()
    self.inBattleground = true
    self.battlegroundStartTime = GetTime()
    self.battlegroundName = GetZoneText()
    
    self:AddBattlegroundEvent("battleground_start", {
        name = self.battlegroundName,
        time = self.battlegroundStartTime
    })
    
    -- Initialize objectives based on battleground type
    self:InitializeObjectives()
    
    -- Scan for players
    self:ScanPlayers()
end

-- Battleground end
function R14Booster.Battleground:OnBattlegroundEnd()
    self.inBattleground = false
    self.battlegroundEndTime = GetTime()
    local duration = self.battlegroundEndTime - self.battlegroundStartTime
    
    self:AddBattlegroundEvent("battleground_end", {
        name = self.battlegroundName,
        duration = duration,
        scores = self.scores
    })
    
    -- Clear data
    self.objectives = {}
    self.scores = {}
    self.players = {}
end

-- Update battleground status
function R14Booster.Battleground:UpdateBattlegroundStatus()
    if not self.inBattleground then return end
    
    -- Update scores
    self:UpdateScores()
    
    -- Update objectives
    self:UpdateObjectives()
end

-- Initialize objectives based on battleground type
function R14Booster.Battleground:InitializeObjectives()
    self.objectives = {}
    
    if self.battlegroundName == "Warsong Gulch" then
        self.objectives = {
            {name = "Alliance Flag", status = "unknown", position = "unknown"},
            {name = "Horde Flag", status = "unknown", position = "unknown"}
        }
    elseif self.battlegroundName == "Arathi Basin" then
        self.objectives = {
            {name = "Stables", status = "neutral", position = "unknown"},
            {name = "Blacksmith", status = "neutral", position = "unknown"},
            {name = "Farm", status = "neutral", position = "unknown"},
            {name = "Lumber Mill", status = "neutral", position = "unknown"},
            {name = "Gold Mine", status = "neutral", position = "unknown"}
        }
    elseif self.battlegroundName == "Alterac Valley" then
        self.objectives = {
            {name = "Stormpike Aid Station", status = "alliance", position = "unknown"},
            {name = "Dun Baldar North Bunker", status = "alliance", position = "unknown"},
            {name = "Dun Baldar South Bunker", status = "alliance", position = "unknown"},
            {name = "Dun Baldar Tower", status = "alliance", position = "unknown"},
            {name = "Icewing Bunker", status = "alliance", position = "unknown"},
            {name = "Stonehearth Bunker", status = "alliance", position = "unknown"},
            {name = "Iceblood Tower", status = "horde", position = "unknown"},
            {name = "Tower Point", status = "horde", position = "unknown"},
            {name = "Frostwolf Keep", status = "horde", position = "unknown"},
            {name = "Frostwolf East Tower", status = "horde", position = "unknown"},
            {name = "Frostwolf West Tower", status = "horde", position = "unknown"}
        }
    end
end

-- Update objectives
function R14Booster.Battleground:UpdateObjectives()
    if not self.inBattleground then return end
    
    -- This is a simplified version - in a real implementation you'd need to
    -- use specific API calls to get objective status for each battleground
    
    if self.battlegroundName == "Warsong Gulch" then
        -- Check flag status (simplified)
        self.objectives[1].status = "alliance" -- Alliance flag
        self.objectives[2].status = "horde" -- Horde flag
    elseif self.battlegroundName == "Arathi Basin" then
        -- Check base status (simplified)
        for i, objective in ipairs(self.objectives) do
            -- In real implementation, you'd check actual base status
            objective.status = "neutral"
        end
    elseif self.battlegroundName == "Alterac Valley" then
        -- Check tower status (simplified)
        for i, objective in ipairs(self.objectives) do
            -- In real implementation, you'd check actual tower status
            if i <= 6 then
                objective.status = "alliance"
            else
                objective.status = "horde"
            end
        end
    end
end

-- Update scores
function R14Booster.Battleground:UpdateScores()
    if not self.inBattleground then return end
    
    local zoneName = GetZoneText()
    
    if zoneName == "Warsong Gulch" then
        self.scores = {
            alliance = GetBattlefieldStatData(1, 1) or 0,
            horde = GetBattlefieldStatData(1, 2) or 0
        }
    elseif zoneName == "Arathi Basin" then
        self.scores = {
            alliance = GetBattlefieldStatData(1, 1) or 0,
            horde = GetBattlefieldStatData(1, 2) or 0
        }
    elseif zoneName == "Alterac Valley" then
        self.scores = {
            alliance = GetBattlefieldStatData(1, 1) or 0,
            horde = GetBattlefieldStatData(1, 2) or 0
        }
    end
end

-- Scan for players in battleground
function R14Booster.Battleground:ScanPlayers()
    if not self.inBattleground then return end
    
    self.players = {}
    
    -- Scan raid members
    local numGroupMembers = GetNumGroupMembers()
    for i = 1, numGroupMembers do
        local unit = "raid" .. i
        if UnitExists(unit) then
            local playerData = {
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
            }
            table.insert(self.players, playerData)
        end
    end
end

-- Arena match start
function R14Booster.Battleground:OnArenaMatchStart()
    self:AddBattlegroundEvent("arena_match_start", {
        time = GetTime()
    })
end

-- Arena match end
function R14Booster.Battleground:OnArenaMatchEnd()
    self:AddBattlegroundEvent("arena_match_end", {
        time = GetTime()
    })
end

-- Update arena opponents
function R14Booster.Battleground:UpdateArenaOpponents()
    -- This would track arena opponents
    -- Implementation depends on specific arena tracking needs
end

-- Add battleground event
function R14Booster.Battleground:AddBattlegroundEvent(eventType, data)
    table.insert(self.events, {
        type = eventType,
        time = GetTime(),
        data = data
    })
    
    -- Keep only last 50 events
    if #self.events > 50 then
        table.remove(self.events, 1)
    end
end

-- Get battleground data
function R14Booster.Battleground:GetBattlegroundData()
    local data = {
        inBattleground = self.inBattleground,
        battlegroundName = self.battlegroundName,
        battlegroundStartTime = self.battlegroundStartTime,
        battlegroundEndTime = self.battlegroundEndTime,
        duration = 0,
        objectives = self.objectives,
        scores = self.scores,
        players = self.players,
        events = self:GetRecentEvents(10)
    }
    
    if self.inBattleground then
        data.duration = GetTime() - self.battlegroundStartTime
    else
        data.duration = self.battlegroundEndTime - self.battlegroundStartTime
    end
    
    return data
end

-- Get recent battleground events
function R14Booster.Battleground:GetRecentEvents(count)
    count = count or 10
    local events = {}
    local startIndex = math.max(1, #self.events - count + 1)
    
    for i = startIndex, #self.events do
        table.insert(events, self.events[i])
    end
    
    return events
end

-- Get battleground statistics
function R14Booster.Battleground:GetBattlegroundStats()
    local stats = {
        totalBattlegrounds = 0,
        totalTime = 0,
        wins = 0,
        losses = 0,
        averageDuration = 0
    }
    
    -- Calculate stats from events
    for _, event in ipairs(self.events) do
        if event.type == "battleground_start" then
            stats.totalBattlegrounds = stats.totalBattlegrounds + 1
        elseif event.type == "battleground_end" then
            stats.totalTime = stats.totalTime + (event.data.duration or 0)
            
            -- Determine win/loss based on scores
            if event.data.scores then
                local allianceScore = event.data.scores.alliance or 0
                local hordeScore = event.data.scores.horde or 0
                
                -- This is simplified - you'd need to check faction
                if allianceScore > hordeScore then
                    stats.wins = stats.wins + 1
                else
                    stats.losses = stats.losses + 1
                end
            end
        end
    end
    
    if stats.totalBattlegrounds > 0 then
        stats.averageDuration = stats.totalTime / stats.totalBattlegrounds
    end
    
    return stats
end

-- Get objective status
function R14Booster.Battleground:GetObjectiveStatus(objectiveName)
    for _, objective in ipairs(self.objectives) do
        if objective.name == objectiveName then
            return objective.status
        end
    end
    return "unknown"
end

-- Get score difference
function R14Booster.Battleground:GetScoreDifference()
    if not self.scores.alliance or not self.scores.horde then
        return 0
    end
    
    return self.scores.alliance - self.scores.horde
end

-- Check if battleground is ending soon
function R14Booster.Battleground:IsBattlegroundEndingSoon()
    if not self.inBattleground then return false end
    
    local duration = GetTime() - self.battlegroundStartTime
    local maxDuration = 1800 -- 30 minutes for most BGs
    
    return duration >= (maxDuration - 300) -- 5 minutes remaining
end

-- Get player count by faction
function R14Booster.Battleground:GetPlayerCountByFaction()
    local allianceCount = 0
    local hordeCount = 0
    
    for _, player in ipairs(self.players) do
        -- This is simplified - you'd need to check actual faction
        if player.class then
            -- Assume first half are alliance, second half are horde
            if allianceCount < hordeCount then
                allianceCount = allianceCount + 1
            else
                hordeCount = hordeCount + 1
            end
        end
    end
    
    return {
        alliance = allianceCount,
        horde = hordeCount,
        total = allianceCount + hordeCount
    }
end 