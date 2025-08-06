-- R14 Booster Helper - Combat Module
-- Handles combat-specific data and events

local addonName, addon = ...

-- Combat tracking
R14Booster.Combat = {
    inCombat = false,
    combatStartTime = 0,
    lastCombatEndTime = 0,
    damageDealt = 0,
    damageTaken = 0,
    healingDone = 0,
    healingTaken = 0,
    kills = 0,
    deaths = 0,
    combatEvents = {}
}

-- Initialize combat tracking
function R14Booster.Combat:Initialize()
    self:RegisterCombatEvents()
end

-- Register combat events
function R14Booster.Combat:RegisterCombatEvents()
    local eventFrame = CreateFrame("Frame")
    eventFrame:RegisterEvent("COMBAT_LOG_EVENT_UNFILTERED")
    eventFrame:RegisterEvent("PLAYER_REGEN_DISABLED")
    eventFrame:RegisterEvent("PLAYER_REGEN_ENABLED")
    eventFrame:RegisterEvent("UNIT_DIED")
    eventFrame:RegisterEvent("PLAYER_DEAD")
    eventFrame:RegisterEvent("PLAYER_ALIVE")
    
    eventFrame:SetScript("OnEvent", function(_, event, ...)
        self:OnCombatEvent(event, ...)
    end)
end

-- Handle combat events
function R14Booster.Combat:OnCombatEvent(event, ...)
    if event == "COMBAT_LOG_EVENT_UNFILTERED" then
        self:HandleCombatLog(CombatLogGetCurrentEventInfo())
    elseif event == "PLAYER_REGEN_DISABLED" then
        self:OnCombatStart()
    elseif event == "PLAYER_REGEN_ENABLED" then
        self:OnCombatEnd()
    elseif event == "UNIT_DIED" then
        local unitGUID = ...
        if unitGUID == UnitGUID("target") then
            self:OnTargetKilled()
        end
    elseif event == "PLAYER_DEAD" then
        self:OnPlayerDeath()
    elseif event == "PLAYER_ALIVE" then
        self:OnPlayerResurrect()
    end
end

-- Handle combat log events
function R14Booster.Combat:HandleCombatLog(...)
    local timestamp, event, _, sourceGUID, sourceName, sourceFlags, sourceRaidFlags, destGUID, destName, destFlags, destRaidFlags, spellId, spellName, spellSchool, amount, overkill, school, resisted, blocked, absorbed, critical, glancing, crushing, isOffHand = ...
    
    local playerGUID = UnitGUID("player")
    
    -- Damage dealt by player
    if sourceGUID == playerGUID and (event == "SPELL_DAMAGE" or event == "RANGE_DAMAGE" or event == "SWING_DAMAGE") then
        self.damageDealt = self.damageDealt + (amount or 0)
        self:AddCombatEvent("damage_dealt", {
            target = destName,
            amount = amount,
            spell = spellName,
            critical = critical
        })
    
    -- Damage taken by player
    elseif destGUID == playerGUID and (event == "SPELL_DAMAGE" or event == "RANGE_DAMAGE" or event == "SWING_DAMAGE") then
        self.damageTaken = self.damageTaken + (amount or 0)
        self:AddCombatEvent("damage_taken", {
            source = sourceName,
            amount = amount,
            spell = spellName,
            critical = critical
        })
    
    -- Healing done by player
    elseif sourceGUID == playerGUID and event == "SPELL_HEAL" then
        self.healingDone = self.healingDone + (amount or 0)
        self:AddCombatEvent("healing_done", {
            target = destName,
            amount = amount,
            spell = spellName,
            critical = critical
        })
    
    -- Healing taken by player
    elseif destGUID == playerGUID and event == "SPELL_HEAL" then
        self.healingTaken = self.healingTaken + (amount or 0)
        self:AddCombatEvent("healing_taken", {
            source = sourceName,
            amount = amount,
            spell = spellName,
            critical = critical
        })
    
    -- Player killed target
    elseif sourceGUID == playerGUID and event == "UNIT_DIED" then
        self.kills = self.kills + 1
        self:AddCombatEvent("kill", {
            target = destName
        })
    end
end

-- Combat start
function R14Booster.Combat:OnCombatStart()
    self.inCombat = true
    self.combatStartTime = GetTime()
    self:AddCombatEvent("combat_start", {
        time = self.combatStartTime
    })
end

-- Combat end
function R14Booster.Combat:OnCombatEnd()
    self.inCombat = false
    self.lastCombatEndTime = GetTime()
    local combatDuration = self.lastCombatEndTime - self.combatStartTime
    
    self:AddCombatEvent("combat_end", {
        duration = combatDuration,
        damageDealt = self.damageDealt,
        damageTaken = self.damageTaken,
        healingDone = self.healingDone,
        healingTaken = self.healingTaken
    })
    
    -- Reset combat stats
    self.damageDealt = 0
    self.damageTaken = 0
    self.healingDone = 0
    self.healingTaken = 0
end

-- Target killed
function R14Booster.Combat:OnTargetKilled()
    self:AddCombatEvent("target_killed", {
        target = UnitName("target")
    })
end

-- Player death
function R14Booster.Combat:OnPlayerDeath()
    self.deaths = self.deaths + 1
    self:AddCombatEvent("player_death", {
        time = GetTime()
    })
end

-- Player resurrect
function R14Booster.Combat:OnPlayerResurrect()
    self:AddCombatEvent("player_resurrect", {
        time = GetTime()
    })
end

-- Add combat event
function R14Booster.Combat:AddCombatEvent(eventType, data)
    table.insert(self.combatEvents, {
        type = eventType,
        time = GetTime(),
        data = data
    })
    
    -- Keep only last 100 events
    if #self.combatEvents > 100 then
        table.remove(self.combatEvents, 1)
    end
end

-- Get combat statistics
function R14Booster.Combat:GetCombatStats()
    local stats = {
        inCombat = self.inCombat,
        combatStartTime = self.combatStartTime,
        lastCombatEndTime = self.lastCombatEndTime,
        damageDealt = self.damageDealt,
        damageTaken = self.damageTaken,
        healingDone = self.healingDone,
        healingTaken = self.healingTaken,
        kills = self.kills,
        deaths = self.deaths,
        totalCombatTime = 0,
        dps = 0,
        hps = 0
    }
    
    if self.inCombat then
        stats.totalCombatTime = GetTime() - self.combatStartTime
    else
        stats.totalCombatTime = self.lastCombatEndTime - self.combatStartTime
    end
    
    if stats.totalCombatTime > 0 then
        stats.dps = stats.damageDealt / stats.totalCombatTime
        stats.hps = stats.healingDone / stats.totalCombatTime
    end
    
    return stats
end

-- Get recent combat events
function R14Booster.Combat:GetRecentEvents(count)
    count = count or 10
    local events = {}
    local startIndex = math.max(1, #self.combatEvents - count + 1)
    
    for i = startIndex, #self.combatEvents do
        table.insert(events, self.combatEvents[i])
    end
    
    return events
end

-- Get spell cooldown information
function R14Booster.Combat:GetSpellCooldowns()
    local cooldowns = {}
    local playerClass = select(2, UnitClass("player"))
    
    -- Get class-specific spells
    local spells = self:GetClassSpells(playerClass)
    
    for spellName, spellId in pairs(spells) do
        local start, duration = GetSpellCooldown(spellId)
        if start > 0 and duration > 0 then
            local remaining = start + duration - GetTime()
            if remaining > 0 then
                table.insert(cooldowns, {
                    name = spellName,
                    id = spellId,
                    remaining = remaining,
                    total = duration
                })
            end
        end
    end
    
    return cooldowns
end

-- Get class-specific spells
function R14Booster.Combat:GetClassSpells(class)
    local spells = {}
    
    if class == "WARRIOR" then
        spells = {
            ["Charge"] = 100,
            ["Heroic Strike"] = 78,
            ["Battle Shout"] = 6673,
            ["Rend"] = 772,
            ["Overpower"] = 7384,
            ["Execute"] = 5308,
            ["Hamstring"] = 1715,
            ["Mortal Strike"] = 12294,
            ["Whirlwind"] = 1680,
            ["Bloodthirst"] = 23881
        }
    elseif class == "PALADIN" then
        spells = {
            ["Holy Light"] = 635,
            ["Flash of Light"] = 19750,
            ["Consecration"] = 26573,
            ["Hammer of Justice"] = 853,
            ["Blessing of Protection"] = 1022,
            ["Blessing of Freedom"] = 1044,
            ["Divine Shield"] = 642,
            ["Hammer of Wrath"] = 24275,
            ["Judgment"] = 20271,
            ["Seal of Command"] = 20375
        }
    elseif class == "HUNTER" then
        spells = {
            ["Aimed Shot"] = 19434,
            ["Multi-Shot"] = 2643,
            ["Arcane Shot"] = 3044,
            ["Concussive Shot"] = 5116,
            ["Serpent Sting"] = 1978,
            ["Rapid Fire"] = 3045,
            ["Trueshot Aura"] = 19506,
            ["Feign Death"] = 5384,
            ["Aspect of the Hawk"] = 13165,
            ["Aspect of the Monkey"] = 13163
        }
    elseif class == "ROGUE" then
        spells = {
            ["Sinister Strike"] = 1752,
            ["Backstab"] = 53,
            ["Eviscerate"] = 2098,
            ["Slice and Dice"] = 5171,
            ["Rupture"] = 1943,
            ["Kidney Shot"] = 408,
            ["Cheap Shot"] = 1833,
            ["Sap"] = 6770,
            ["Stealth"] = 1784,
            ["Vanish"] = 1856
        }
    elseif class == "PRIEST" then
        spells = {
            ["Heal"] = 2054,
            ["Greater Heal"] = 2060,
            ["Flash Heal"] = 2061,
            ["Power Word: Shield"] = 17,
            ["Smite"] = 585,
            ["Mind Blast"] = 8092,
            ["Shadow Word: Pain"] = 589,
            ["Psychic Scream"] = 8122,
            ["Dispel Magic"] = 988,
            ["Power Word: Fortitude"] = 1243
        }
    elseif class == "SHAMAN" then
        spells = {
            ["Lightning Bolt"] = 403,
            ["Chain Lightning"] = 421,
            ["Healing Wave"] = 331,
            ["Lesser Healing Wave"] = 8004,
            ["Chain Heal"] = 1064,
            ["Earth Shock"] = 8042,
            ["Frost Shock"] = 8056,
            ["Flame Shock"] = 8050,
            ["Lightning Shield"] = 324,
            ["Water Shield"] = 52127
        }
    elseif class == "MAGE" then
        spells = {
            ["Fireball"] = 133,
            ["Frostbolt"] = 116,
            ["Arcane Missiles"] = 5143,
            ["Pyroblast"] = 11366,
            ["Blast Wave"] = 11113,
            ["Cone of Cold"] = 120,
            ["Blink"] = 1953,
            ["Polymorph"] = 118,
            ["Counterspell"] = 2139,
            ["Ice Block"] = 11958
        }
    elseif class == "WARLOCK" then
        spells = {
            ["Shadow Bolt"] = 686,
            ["Immolate"] = 348,
            ["Corruption"] = 172,
            ["Siphon Life"] = 18265,
            ["Drain Life"] = 689,
            ["Fear"] = 5782,
            ["Death Coil"] = 6789,
            ["Soul Fire"] = 6353,
            ["Conflagrate"] = 17962,
            ["Shadowburn"] = 17877
        }
    elseif class == "DRUID" then
        spells = {
            ["Wrath"] = 5176,
            ["Starfire"] = 2912,
            ["Moonfire"] = 8921,
            ["Healing Touch"] = 5185,
            ["Regrowth"] = 8936,
            ["Rejuvenation"] = 774,
            ["Tranquility"] = 740,
            ["Bash"] = 5211,
            ["Ravage"] = 6785,
            ["Prowl"] = 5215
        }
    end
    
    return spells
end

-- Get item cooldowns
function R14Booster.Combat:GetItemCooldowns()
    local cooldowns = {}
    
    -- Check trinkets
    local trinket1 = GetInventoryItemID("player", 13) -- Trinket 1
    local trinket2 = GetInventoryItemID("player", 14) -- Trinket 2
    
    if trinket1 then
        local start, duration = GetInventoryItemCooldown(13)
        if start > 0 and duration > 0 then
            local remaining = start + duration - GetTime()
            if remaining > 0 then
                local itemName = GetItemInfo(trinket1)
                table.insert(cooldowns, {
                    name = itemName or "Trinket 1",
                    slot = 13,
                    remaining = remaining,
                    total = duration
                })
            end
        end
    end
    
    if trinket2 then
        local start, duration = GetInventoryItemCooldown(14)
        if start > 0 and duration > 0 then
            local remaining = start + duration - GetTime()
            if remaining > 0 then
                local itemName = GetItemInfo(trinket2)
                table.insert(cooldowns, {
                    name = itemName or "Trinket 2",
                    slot = 14,
                    remaining = remaining,
                    total = duration
                })
            end
        end
    end
    
    return cooldowns
end

-- Get target threat information
function R14Booster.Combat:GetTargetThreat()
    if not UnitExists("target") then
        return nil
    end
    
    local threat = {
        playerThreat = 0,
        playerThreatPercent = 0,
        maxThreat = 0,
        maxThreatUnit = nil
    }
    
    -- Get threat for current target
    local playerThreat = UnitThreatSituation("player", "target")
    if playerThreat then
        threat.playerThreat = playerThreat
        threat.playerThreatPercent = (playerThreat / 100) * 100
    end
    
    -- Get max threat (simplified - in real implementation you'd need to check all units)
    local maxThreat = 0
    local maxThreatUnit = nil
    
    -- Check party/raid members
    local groupType = IsInRaid() and "raid" or "party"
    local groupSize = GetNumGroupMembers()
    
    for i = 1, groupSize do
        local unit = groupType .. i
        if UnitExists(unit) and UnitExists("target") then
            local unitThreat = UnitThreatSituation(unit, "target")
            if unitThreat and unitThreat > maxThreat then
                maxThreat = unitThreat
                maxThreatUnit = unit
            end
        end
    end
    
    threat.maxThreat = maxThreat
    threat.maxThreatUnit = maxThreatUnit
    
    return threat
end 