# R14 Booster - Arduino Integration

This project combines computer vision with Arduino control to automatically detect and click buttons in WoW Classic using `/click` commands.

## 🎯 How It Works

1. **Screenshot Analysis**: Takes screenshots and uses GPT-4 Vision to detect buttons
2. **Button Mapping**: Maps detected button names to WoW Classic UI button names
3. **Arduino Control**: Sends commands to Arduino to execute WoW commands like `/click BattlefieldFrameJoinButton`

## 🔧 Setup

### Prerequisites
- Python 3.8+
- Arduino with serial communication capability
- WoW Classic Era installed
- OpenAI API key

### Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Run setup to configure your environment
python setup.py

# Connect Arduino and upload the controller sketch
# (arduino_controller.ino)
```

## 🔐 Security & API Keys

### OpenAI API Key Setup
1. **Get your API key** from [OpenAI Platform](https://platform.openai.com/api-keys)
2. **Create a `.env` file** in the project root:
   ```
   OPENAI_API_KEY=your_actual_api_key_here
   ```
3. **Never commit your API key** - the `.gitignore` file protects sensitive data

### Environment Variables
The system uses environment variables for security:
- `OPENAI_API_KEY` - Your OpenAI API key (required)
- `ARDUINO_PORT` - Arduino port (optional, auto-detected)
- `ARDUINO_BAUDRATE` - Arduino baud rate (optional, default: 9600)

### Security Features
- ✅ **API keys never stored in code**
- ✅ **Environment variables for sensitive data**
- ✅ **Comprehensive .gitignore** protects secrets
- ✅ **Debug screenshots** saved locally only
- ✅ **Cache files** excluded from git

## 📋 Button Mapping

The system maps button names to WoW Classic UI button names:

| Button Name | WoW UI Button Name | Action |
|-------------|-------------------|---------|
| Login | ENTER | Single ENTER key press |
| Connect | ENTER | Single ENTER key press |
| Enter World | ENTER | Single ENTER key press |
| Join Battle | BattlefieldFrameJoinButton | `/click` command |
| Enter Battle | PVPReadyDialogEnterBattleButton | `/click` command |
| Leave Battleground | WorldStateScoreFrameLeaveButton | `/click` command |
| Cancel Queue | BattlefieldFrameCancelButton | `/click` command |
| Queue as Group | BattlefieldFrameGroupJoinButton | `/click` command |
| Confirm PvP Queue | StaticPopup1Button1 | `/click` command |

## 🚀 Usage

### Test Arduino Integration
```bash
# Test without sending commands
python test_arduino_integration.py --no-arduino

# Test with Arduino (will send actual commands)
python test_arduino_integration.py
```

### Analyze Images
```bash
# Analyze a specific image
python describe_image.py images/1.png

# Analyze with Arduino disabled (safe testing)
python describe_image.py --no-arduino images/1.png
```

### Monitor Display
```bash
# Monitor display 2 for buttons (every 20 seconds)
python describe_image.py --monitor

# Monitor with Arduino disabled
python describe_image.py --no-arduino --monitor

# Monitor specific display
python describe_image.py --display=1 --monitor
```

### Take Screenshots
```bash
# Screenshot main monitor
python describe_image.py

# Screenshot specific display
python describe_image.py --display=2
```

## 🎮 Arduino Commands

When a button is detected, the system sends commands to Arduino based on the button type:

### For ENTER Buttons (Login, Connect, Enter World):
- **Single ENTER key press** - Activates the default button

### For Regular Buttons:
1. **Enter** - Opens chat
2. **Type**: `/click <ButtonUIName>` - The WoW command
3. **Enter** - Executes the command

**Example for "Join Battle":**
```
Enter
/click BattlefieldFrameJoinButton
Enter
```

**Example for "Login":**
```
Enter
```

## 🔍 Button Detection

The system uses GPT-4 Vision to detect these buttons:
- Enter Battle
- Leave Battleground  
- Join Battleground
- Login
- Accept
- Cancel
- Close
- And other game interface buttons

## ⚙️ Configuration

### Adding New Buttons
Edit `describe_image.py` and add to the `button_map`:

```python
button_map = {
    "Your Button Name": "WoWUIButtonName",
    # ... existing buttons
}
```

### Arduino Port
The system automatically detects Arduino ports. If you need to specify a custom port:

```python
arduino = ArduinoController(port="/dev/tty.usbserial-*")
```

## 🛡️ Safety Features

- **`--no-arduino` flag**: Test detection without sending commands
- **Button validation**: Only executes commands for buttons in the mapping
- **Error handling**: Graceful handling of Arduino connection issues

## 📊 Monitoring

The system provides detailed logging:
- ✅ Button detection with coordinates
- 🎯 Button mapping resolution
- 🎮 WoW command execution
- 📡 Arduino communication status

## 🔧 Troubleshooting

### Arduino Not Detected
1. Check USB connection
2. Verify Arduino is powered
3. Check port permissions
4. Try different port patterns

### Commands Not Executing
1. Ensure WoW Classic is focused
2. Check chat is not in combat mode
3. Verify button UI names are correct
4. Test with `--no-arduino` flag first

### Button Detection Issues
1. Ensure good screenshot quality
2. Check button is visible in screenshot
3. Verify button name matches expected format
4. Test with sample images first

## 📁 File Structure

```
r14-booster/
├── describe_image.py      # Main button detection and Arduino integration
├── arduino_controller.py  # Alternative Arduino controller
├── auto_join_battle.py   # Simple join battle automation
├── arduino_controller.ino # Arduino sketch
├── test_arduino_integration.py # Test suite
├── requirements.txt       # Python dependencies
└── images/               # Sample images for testing
```

## 🤝 Contributing

1. Test with `--no-arduino` flag first
2. Add new buttons to `button_map`
3. Test Arduino integration
4. Update documentation

## ⚠️ Disclaimer

This tool is for educational purposes. Use responsibly and in accordance with WoW Classic's Terms of Service. 