# R14 Booster Helper - Installation Guide

## 📁 Installation Steps

### Step 1: Locate Your WoW Classic Era AddOns Folder

**Windows:**
```
C:\Program Files (x86)\World of Warcraft\_classic_\Interface\AddOns\
```

**macOS:**
```
/Applications/World of Warcraft/_classic_/Interface/AddOns/
```

**Linux:**
```
~/.wine/drive_c/Program Files (x86)/World of Warcraft/_classic_/Interface/AddOns/
```

### Step 2: Create the Addon Folder

1. Navigate to your `Interface\AddOns\` folder
2. Create a new folder named `R14Booster`
3. The path should look like: `Interface\AddOns\R14Booster\`

### Step 3: Copy Addon Files

Copy all these files into the `R14Booster` folder:

```
R14Booster/
├── R14Booster.toc              # Addon metadata
├── R14Booster.lua              # Main addon file
├── R14BoosterUI.lua            # UI components
├── R14BoosterData.lua          # Data collection
├── R14BoosterCombat.lua        # Combat tracking
├── R14BoosterBattleground.lua  # BG tracking
└── README.md                   # Documentation
```

### Step 4: Verify Installation

1. **Start WoW Classic Era**
2. **Check Addon List**: Go to Character Selection → AddOns
3. **Look for "R14 Booster Helper"** in the list
4. **Ensure it's enabled** (checkbox should be checked)

### Step 5: Test the Addon

1. **Enter the game**
2. **Type `/r14`** in chat
3. **You should see the addon window appear**
4. **Try `/r14 help`** for available commands

## 🔧 Troubleshooting

### Addon Not Showing in List
- **Check file structure**: Ensure all files are in the correct folder
- **Check TOC file**: Make sure `R14Booster.toc` exists and has correct content
- **Restart WoW**: Close and reopen the game
- **Check Interface version**: Ensure TOC file has correct interface version

### Addon Shows as "Out of Date"
- **Update Interface version**: Edit `R14Booster.toc` and change the interface version
- **Current version**: Change to `## Interface: 11404` (or latest)

### Window Not Appearing
- **Type `/r14`**: The window might be hidden
- **Check chat**: Look for addon messages
- **Reload UI**: Type `/reload` in chat

### No Data Displayed
- **Wait for data**: Some data takes time to populate
- **Check if in-game**: Data only shows when fully loaded
- **Try different zones**: Some data is zone-specific

## 📋 Quick Commands

Once installed, use these commands:

```
/r14          - Show addon window
/r14 hide     - Hide addon window  
/r14 toggle   - Toggle window visibility
/r14 help     - Show help information
```

## 🎯 Features to Test

### Basic Functionality
- [ ] Window appears when typing `/r14`
- [ ] Window is draggable
- [ ] Data updates in real-time
- [ ] Scroll works in the window

### Data Categories
- [ ] Player information shows
- [ ] Target information updates
- [ ] Location data displays
- [ ] Combat status works
- [ ] Group information shows

### Battleground Features
- [ ] Join a battleground
- [ ] Check if BG data appears
- [ ] Verify scores update
- [ ] Test objective tracking

## 🔄 Updating the Addon

### Manual Update
1. **Backup** your current addon folder
2. **Delete** the old `R14Booster` folder
3. **Copy** new files to the same location
4. **Restart** WoW or reload UI

### Automatic Update (if using addon manager)
- **CurseForge**: Update through the app
- **WoWUp**: Update through the app
- **Manual**: Follow manual update steps

## 🛡️ Safety Notes

- **Backup**: Always backup your addon folder before updates
- **Test**: Test the addon in a safe environment first
- **Compatibility**: Check for conflicts with other addons
- **Performance**: Monitor game performance after installation

## 📞 Getting Help

If you encounter issues:

1. **Check this guide** for common solutions
2. **Try `/r14 help`** in-game
3. **Restart WoW** and try again
4. **Check file permissions** (especially on macOS/Linux)
5. **Verify WoW Classic Era** (not retail WoW)

## ✅ Installation Checklist

- [ ] Found WoW Classic Era AddOns folder
- [ ] Created R14Booster folder
- [ ] Copied all addon files
- [ ] Started WoW Classic Era
- [ ] Checked addon is enabled
- [ ] Typed `/r14` in-game
- [ ] Window appeared with data
- [ ] Tested basic functionality

**Congratulations!** You've successfully installed the R14 Booster Helper addon! 🎉

---

**Need more help?** Check the main README.md file for detailed documentation. 