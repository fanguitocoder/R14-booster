-- R14 Booster Helper - UI Module
-- Additional UI components and styling

local addonName, addon = ...

-- Color constants
R14Booster.Colors = {
    White = {1, 1, 1},
    Yellow = {1, 1, 0},
    Green = {0, 1, 0},
    Red = {1, 0, 0},
    Blue = {0, 0, 1},
    Orange = {1, 0.5, 0},
    Gray = {0.5, 0.5, 0.5},
    LightGray = {0.7, 0.7, 0.7},
    DarkGray = {0.3, 0.3, 0.3}
}

-- Create a styled button
function R14Booster:CreateStyledButton(parent, text, size, onClick)
    local button = CreateFrame("Button", nil, parent, "UIPanelButtonTemplate")
    button:SetSize(size.width or 80, size.height or 25)
    button:SetText(text)
    button:SetScript("OnClick", onClick)
    
    -- Custom styling
    button:SetNormalFontObject("GameFontNormalSmall")
    button:SetHighlightFontObject("GameFontHighlightSmall")
    
    return button
end

-- Create a styled text frame
function R14Booster:CreateStyledText(parent, text, size, color)
    local textFrame = parent:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    textFrame:SetText(text)
    if color then
        textFrame:SetTextColor(unpack(color))
    end
    if size then
        textFrame:SetSize(size.width, size.height)
    end
    return textFrame
end

-- Create a progress bar
function R14Booster:CreateProgressBar(parent, width, height)
    local bar = CreateFrame("StatusBar", nil, parent)
    bar:SetSize(width, height)
    
    -- Background
    local bg = bar:CreateTexture(nil, "BACKGROUND")
    bg:SetAllPoints()
    bg:SetColorTexture(0.2, 0.2, 0.2, 0.8)
    
    -- Border
    local border = bar:CreateTexture(nil, "BORDER")
    border:SetAllPoints()
    border:SetColorTexture(0.5, 0.5, 0.5, 1)
    
    -- Fill texture
    local fill = bar:CreateTexture(nil, "ARTWORK")
    fill:SetAllPoints()
    fill:SetColorTexture(0, 1, 0, 1)
    bar:SetStatusBarTexture(fill)
    
    -- Text
    local text = bar:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    text:SetPoint("CENTER", bar, "CENTER")
    text:SetTextColor(1, 1, 1)
    bar.text = text
    
    return bar
end

-- Create a tooltip
function R14Booster:CreateTooltip(parent, text)
    local tooltip = CreateFrame("Frame", nil, parent)
    tooltip:SetSize(200, 100)
    tooltip:SetFrameStrata("TOOLTIP")
    
    -- Background
    local bg = tooltip:CreateTexture(nil, "BACKGROUND")
    bg:SetAllPoints()
    bg:SetColorTexture(0, 0, 0, 0.9)
    
    -- Border
    local border = tooltip:CreateTexture(nil, "BORDER")
    border:SetAllPoints()
    border:SetColorTexture(1, 1, 1, 1)
    
    -- Text
    local textFrame = tooltip:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    textFrame:SetPoint("TOPLEFT", tooltip, "TOPLEFT", 5, -5)
    textFrame:SetPoint("BOTTOMRIGHT", tooltip, "BOTTOMRIGHT", -5, 5)
    textFrame:SetText(text)
    textFrame:SetJustifyH("LEFT")
    textFrame:SetJustifyV("TOP")
    
    tooltip:Hide()
    return tooltip
end

-- Create a minimap button
function R14Booster:CreateMinimapButton()
    local minimapButton = CreateFrame("Button", "R14BoosterMinimapButton", Minimap)
    minimapButton:SetSize(32, 32)
    minimapButton:SetFrameStrata("MEDIUM")
    
    -- Icon
    local icon = minimapButton:CreateTexture(nil, "BACKGROUND")
    icon:SetAllPoints()
    icon:SetTexture("Interface\\Icons\\INV_Misc_QuestionMark")
    
    -- Highlight
    local highlight = minimapButton:CreateTexture(nil, "OVERLAY")
    highlight:SetAllPoints()
    highlight:SetTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight")
    highlight:SetBlendMode("ADD")
    highlight:Hide()
    
    -- Events
    minimapButton:SetScript("OnEnter", function(self)
        highlight:Show()
        GameTooltip:SetOwner(self, "ANCHOR_LEFT")
        GameTooltip:SetText("R14 Booster Helper")
        GameTooltip:AddLine("Click to toggle window", 1, 1, 1)
        GameTooltip:Show()
    end)
    
    minimapButton:SetScript("OnLeave", function(self)
        highlight:Hide()
        GameTooltip:Hide()
    end)
    
    minimapButton:SetScript("OnClick", function(self, button)
        if button == "LeftClick" then
            R14Booster:ToggleWindow()
        end
    end)
    
    -- Position
    local angle = math.rad(0)
    local cos = math.cos(angle)
    local sin = math.sin(angle)
    local minimapShape = "ROUND"
    
    local round = function(x) return math.floor(x + 0.5) end
    
    local function updatePosition()
        local mx, my = Minimap:GetCenter()
        local px = mx + (cos * 80)
        local py = my + (sin * 80)
        minimapButton:SetPoint("TOPLEFT", Minimap, "TOPLEFT", px - 16, py + 16)
    end
    
    updatePosition()
    return minimapButton
end

-- Create a data export frame
function R14Booster:CreateDataExportFrame()
    local exportFrame = CreateFrame("Frame", "R14BoosterExportFrame", UIParent)
    exportFrame:SetSize(300, 200)
    exportFrame:SetPoint("CENTER")
    exportFrame:SetFrameStrata("DIALOG")
    
    -- Background
    local bg = exportFrame:CreateTexture(nil, "BACKGROUND")
    bg:SetAllPoints()
    bg:SetColorTexture(0, 0, 0, 0.9)
    
    -- Border
    local border = exportFrame:CreateTexture(nil, "BORDER")
    border:SetAllPoints()
    border:SetColorTexture(1, 1, 1, 1)
    
    -- Title
    local title = exportFrame:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    title:SetPoint("TOP", exportFrame, "TOP", 0, -10)
    title:SetText("Export Game Data")
    title:SetTextColor(1, 1, 0)
    
    -- Export button
    local exportBtn = self:CreateStyledButton(exportFrame, "Export JSON", {width = 100, height = 25})
    exportBtn:SetPoint("TOP", exportFrame, "TOP", 0, -40)
    exportBtn:SetScript("OnClick", function()
        local data = self:ExportGameDataAsJSON()
        self:CopyToClipboard(data)
        self:Print("Game data copied to clipboard!")
    end)
    
    -- Close button
    local closeBtn = self:CreateStyledButton(exportFrame, "Close", {width = 80, height = 25})
    closeBtn:SetPoint("BOTTOM", exportFrame, "BOTTOM", 0, 10)
    closeBtn:SetScript("OnClick", function() exportFrame:Hide() end)
    
    exportFrame:Hide()
    return exportFrame
end

-- Export game data as JSON
function R14Booster:ExportGameDataAsJSON()
    local data = {
        timestamp = time(),
        player = {
            name = UnitName("player"),
            level = UnitLevel("player"),
            class = select(2, UnitClass("player")),
            health = UnitHealth("player"),
            maxHealth = UnitHealthMax("player"),
            power = UnitPower("player"),
            maxPower = UnitPowerMax("player"),
            powerType = UnitPowerType("player"),
            inCombat = UnitAffectingCombat("player")
        },
        location = {
            zone = GetZoneText(),
            subzone = GetSubZoneText(),
            map = GetMapName()
        },
        target = UnitExists("target") and {
            name = UnitName("target"),
            level = UnitLevel("target"),
            class = select(2, UnitClass("target")),
            health = UnitHealth("target"),
            maxHealth = UnitHealthMax("target"),
            power = UnitPower("target"),
            maxPower = UnitPowerMax("target"),
            powerType = UnitPowerType("target"),
            classification = UnitClassification("target"),
            reaction = UnitReaction("player", "target"),
            inCombat = UnitAffectingCombat("target")
        } or nil,
        battleground = {
            name = select(1, GetBattlefieldStatus(1)),
            status = select(5, GetBattlefieldStatus(1))
        },
        group = {
            type = IsInRaid() and "Raid" or (IsInGroup() and "Party" or "Solo"),
            size = IsInGroup() and GetNumGroupMembers() or 1
        }
    }
    
    -- Convert to JSON string (simple implementation)
    local json = self:TableToJSON(data)
    return json
end

-- Simple table to JSON converter
function R14Booster:TableToJSON(t)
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

-- Copy text to clipboard
function R14Booster:CopyToClipboard(text)
    -- This is a simplified version - in a real implementation you'd need
    -- to use a more sophisticated clipboard method
    self:Print("Data exported (simulated clipboard copy)")
end 