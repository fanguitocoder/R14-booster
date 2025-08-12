# Movement Paths System

This folder contains JSON files that define specific movement strategies for different situations in WoW PvP.

## How It Works

Instead of relying on ChatGPT's generic responses, this system uses manually crafted movement paths that you can fine-tune for your specific needs.

## File Format

Each JSON file follows this structure:

```json
{
    "name": "Strategy Name",
    "description": "What this strategy does",
    "situation": "situation_key",
    "strategy": "Brief strategy description",
    "movements": [
        {
            "key": "w",           // Key to press (w, a, s, d, q, e)
            "duration": 4.0,      // How long to hold the key (seconds)
            "wait": 0.5,          // Wait time after releasing key (seconds)
            "description": "What this movement does"
        },
        {
            "wait": 1.0,          // Just wait (no key press)
            "description": "Pause for positioning"
        }
    ],
    "notes": "Additional notes and tips"
}
```

## Available Situations

- **gate_exit**: Getting out of a gate/tunnel
- **flag_capture**: Moving to capture a flag
- **retreat**: Running away from danger
- **positioning**: Moving to strategic position
- **default**: Fallback movement when no specific situation

## Customization

1. **Edit existing paths**: Modify the duration and wait times to match your movement speed
2. **Add new paths**: Create new JSON files for new situations
3. **Test and adjust**: Use the test functions to see how movements feel

## Movement Keys

- **W**: Forward
- **S**: Backward  
- **A**: Turn left
- **D**: Turn right
- **Q**: Strafe left
- **E**: Strafe right

## Duration Calibration

The durations are based on your calibrated movement system:
- 0.5s = 180° rotation
- 2.0s = 10 yards forward
- Adjust these values based on your WoW settings and movement speed

## Tips

- Start with conservative movements and increase as needed
- Add pauses between movements for natural behavior
- Test each path individually before using in combat
- Keep movements simple and predictable for reliability
