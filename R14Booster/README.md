# R14 Booster Helper Addon

A comprehensive WoW Classic Era addon that provides detailed game state information to help AI detectors (like ChatGPT or OpenCV) work more accurately.

## 🎯 Features

### 📊 **Real-time Game Data**
- **Player Information**: Health, mana, level, class, position, combat status
- **Target Information**: Health, level, class, reaction, combat status
- **Location Data**: Zone, subzone, map coordinates, instance type
- **Battleground Data**: Scores, objectives, player counts, duration
- **Combat Tracking**: Damage dealt/taken, healing, kills, deaths, DPS/HPS
- **Group Information**: Party/raid members, roles, health status
- **Equipment Data**: Item levels, equipped items, average item level

### 🎮 **Battleground Support**
- **Warsong Gulch**: Flag status, capture tracking
- **Arathi Basin**: Base control status, resource tracking
- **Alterac Valley**: Tower status, objective tracking
- **Arena Support**: Match tracking, opponent information

### ⚔️ **Combat Analysis**
- **Spell Cooldowns**: Class-specific spell tracking
- **Item Cooldowns**: Trinket and item cooldown monitoring
- **Threat Tracking**: Target threat analysis
- **Combo Points**: Rogue/Druid combo point tracking
- **Buffs/Debuffs**: Player and target buff/debuff monitoring

### 📈 **Data Export**
- **JSON Export**: Structured data for AI processing
- **Real-time Updates**: 100ms update interval
- **Event Logging**: Combat and battleground event history
- **Statistics**: Performance metrics and tracking

## 🚀 Installation

1. **Download** the addon files to your WoW Classic Era `Interface/AddOns/` folder
2. **Create folder**: `Interface/AddOns/R14Booster/`
3. **Copy files** into the folder
4. **Restart WoW** or reload UI (`/reload`)
5. **Type `/r14`** to open the addon window

## 📋 Usage

### Basic Commands
```
/r14          - Show the addon window
/r14 hide     - Hide the addon window
/r14 toggle   - Toggle window visibility
/r14 help     - Show help information
```

### Window Features
- **Draggable**: Click and drag to move the window
- **Resizable**: Adjust window size as needed
- **Scrollable**: Scroll through detailed information
- **Real-time**: Updates every 100ms automatically

## 📊 Data Categories

### Player Information
```
Name: PlayerName (Level 60 Warrior)
Health: 5000/5000 (100.0%)
Rage: 0/100
In Combat: No
Position: 45.2, 67.8
```

### Target Information
```
Name: EnemyPlayer
Level: 60
Class: Mage
Health: 2500/3000 (83.3%)
Mana: 1500/2000
Classification: Player
Reaction: Hostile
```

### Location Data
```
Zone: Warsong Gulch
Subzone: 
Map: Warsong Gulch
Instance: Yes
Instance Type: battleground
```

### Battleground Data
```
BG: Warsong Gulch
Status: Active
Alliance: 2
Horde: 1
Duration: 15:30
```

### Combat Statistics
```
In Combat: Yes
Combo Points: 3
Damage Dealt: 15000
Damage Taken: 8000
Healing Done: 5000
DPS: 1500
HPS: 500
```

## 🔧 Configuration

### Saved Variables
The addon saves your preferences:
- Window position and size
- Display settings
- Update frequency
- Data collection preferences

### Customization
You can modify the addon to:
- Add new data categories
- Change update frequency
- Customize display format
- Add new battleground support

## 📁 File Structure

```
R14Booster/
├── R14Booster.toc              # Addon metadata
├── R14Booster.lua              # Main addon file
├── R14BoosterUI.lua            # UI components
├── R14BoosterData.lua          # Data collection
├── R14BoosterCombat.lua        # Combat tracking
├── R14BoosterBattleground.lua  # BG tracking
└── README.md                   # This file
```

## 🤖 AI Integration

### JSON Data Export
The addon provides structured JSON data perfect for AI analysis:

```json
{
  "timestamp": 1234567890,
  "player": {
    "name": "PlayerName",
    "level": 60,
    "class": "Warrior",
    "health": 5000,
    "maxHealth": 5000,
    "healthPercent": 100.0,
    "inCombat": false
  },
  "target": {
    "name": "EnemyPlayer",
    "level": 60,
    "class": "Mage",
    "health": 2500,
    "maxHealth": 3000,
    "healthPercent": 83.3
  },
  "location": {
    "zone": "Warsong Gulch",
    "instance": true,
    "instanceType": "battleground"
  },
  "battleground": {
    "inBattleground": true,
    "battlegroundName": "Warsong Gulch",
    "scores": {
      "alliance": 2,
      "horde": 1
    }
  }
}
```

### Use Cases
- **ChatGPT Analysis**: Send game state data for AI decision making
- **OpenCV Integration**: Provide context for computer vision analysis
- **Automation**: Enable precise game state awareness
- **Logging**: Track player performance and behavior

## 🛡️ Privacy & Performance

### Data Collection
- **Local Only**: All data stays on your computer
- **No Network**: No data is sent to external servers
- **Optional Export**: JSON export only when requested
- **Memory Efficient**: Minimal memory footprint

### Performance
- **Optimized Updates**: 100ms intervals with efficient processing
- **Event-Driven**: Only updates when relevant events occur
- **Lua Optimized**: Efficient code for smooth performance
- **Minimal Impact**: Designed to not affect game performance

## 🔄 Updates

### Version History
- **v1.0.0**: Initial release with comprehensive data collection

### Planned Features
- **More Battlegrounds**: Additional BG support
- **Advanced Combat**: More detailed combat analysis
- **Custom UI**: User-customizable interface
- **Data Visualization**: Charts and graphs
- **Export Formats**: Additional export options

## 🐛 Troubleshooting

### Common Issues
1. **Addon not loading**: Check file structure and TOC file
2. **Window not showing**: Type `/r14` to show window
3. **No data displayed**: Ensure you're in-game and not in loading screen
4. **Performance issues**: Reduce update frequency if needed

### Debug Commands
```
/r14 debug     - Enable debug mode (if implemented)
/r14 reset     - Reset saved variables
/r14 export    - Export current data to chat
```

## 🤝 Contributing

### Development
1. **Fork** the repository
2. **Create** feature branch
3. **Test** thoroughly in-game
4. **Submit** pull request

### Testing
- Test in different battlegrounds
- Verify data accuracy
- Check performance impact
- Ensure compatibility

## ⚠️ Disclaimer

This addon is for educational and personal use. Please:
- **Respect ToS**: Use responsibly and within game rules
- **No Automation**: Don't use for automated gameplay
- **Fair Play**: Use to enhance, not replace, gameplay
- **Privacy**: Be mindful of data collection and sharing

## 📞 Support

For issues or questions:
- **In-game**: Type `/r14 help`
- **Documentation**: Check this README
- **Community**: Share with other users

---

**R14 Booster Helper** - Making AI detection more accurate, one battleground at a time! 🎯 