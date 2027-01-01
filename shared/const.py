# shared/const.py - Device type constants and classification rules

# Core Audio terminal types
TERMINAL_HEADPHONE = "hdph"      # Headphones
TERMINAL_SPEAKER = "hphd"        # Speakers
TERMINAL_BLUETOOTH = "blue"      # Bluetooth transport

# Bluetooth minor types
BLUETOOTH_HEADSET = "Headset"
BLUETOOTH_SPEAKER = "Speaker"

# Default device classifications (can be overridden)
DEFAULT_HEADPHONE_TERMINAL = TERMINAL_HEADPHONE
DEFAULT_SPEAKER_TERMINAL = TERMINAL_SPEAKER

# Speaker name patterns that should override terminal type
SPEAKER_NAME_PATTERNS = [
    "EDIFIER",    # EDIFIER R1280DBs, etc.
    "JBL",        # JBL speakers
    "LOGITECH",   # Logitech speakers
    "Bose",       # Bose speakers
    "Creative",   # Creative speakers
]

# Headphone name patterns (should NOT be classified as speakers)
HEADPHONE_NAME_PATTERNS = [
    "Headset",
    "Bluetooth Headset",
]

# Classification result
class DeviceClass:
    HEADPHONE = "headphone"
    SPEAKER = "speaker"
    UNKNOWN = "unknown"

    def __str__(self):
        return self.value

    def __repr__(self):
        return f"DeviceClass.{self.value.upper()}"


def is_speaker_name(name: str) -> bool:
    """Check if device name suggests this is a speaker."""
    name_upper = name.upper()
    for pattern in SPEAKER_NAME_PATTERNS:
        if pattern.upper() in name_upper:
            return True
    return False


def is_headphone_name(name: str) -> bool:
    """Check if device name suggests this is headphones."""
    name_upper = name.upper()
    for pattern in HEADPHONE_NAME_PATTERNS:
        if pattern.upper() in name_upper:
            return True
    return False


def classify_device(terminal_type: str, transport: str, name: str) -> DeviceClass:
    """
    Classify an audio device as headphone or speaker.
    
    Priority rules (from issue #9253):
    1. If terminal type is HEADPHONES -> headphone
    2. If Bluetooth output and name doesn't match speaker list -> headphone  
    3. If name matches speaker patterns -> speaker (can override terminal type)
    4. Default: use terminal type
    
    The key fix for #9253: speaker name patterns should be able to override
    the terminal type check for devices like EDIFIER R1280DBs.
    """
    # Rule 1: Check if name suggests speaker (can override terminal type)
    if is_speaker_name(name):
        return DeviceClass.SPEAKER
    
    # Rule 2: Check if name suggests headphones
    if is_headphone_name(name) and not is_speaker_name(name):
        return DeviceClass.HEADPHONE
    
    # Rule 3: Terminal type based classification
    if terminal_type == TERMINAL_HEADPHONE:
        return DeviceClass.HEADPHONE
    elif terminal_type == TERMINAL_SPEAKER:
        return DeviceClass.SPEAKER
    
    # Rule 4: Bluetooth default - if no terminal type info, check name
    if transport == TERMINAL_BLUETOOTH and not is_speaker_name(name):
        # Check if this is a known speaker despite Bluetooth
        if is_speaker_name(name):
            return DeviceClass.SPEAKER
        return DeviceClass.HEADPHONE
    
    # Rule 5: Unknown/fallback
    return DeviceClass.UNKNOWN
