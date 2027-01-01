#!/usr/bin/env python3
"""Tests for audio device classification (issue #9253)."""

import sys
sys.path.insert(0, '/var/lib/alan-portfolio/workspaces/ryan/cobalt-studio-148')

from shared.const import (
    DeviceClass,
    classify_device,
    is_speaker_name,
    is_headphone_name,
    TERMINAL_HEADPHONE,
    TERMINAL_SPEAKER,
    TERMINAL_BLUETOOTH,
    SPEAKER_NAME_PATTERNS,
)


def test_is_speaker_name():
    """Test speaker name pattern matching."""
    # Should match speaker patterns
    assert is_speaker_name("EDIFIER R1280DBs") == True, "EDIFIER should match"
    assert is_speaker_name("JBL Control") == True, "JBL should match"
    assert is_speaker_name("Logitech Z623") == True, "Logitech should match"
    assert is_speaker_name("Bose Speaker") == True, "Bose should match"
    assert is_speaker_name("Creative T3000") == True, "Creative should match"
    
    # Should not match
    assert is_speaker_name("MacBook Pro Speakers") == False, "Built-in should not match generic"
    assert is_speaker_name("Headphone") == False, "Headphone should not match"
    assert is_speaker_name("") == False, "Empty name should not match"


def test_is_headphone_name():
    """Test headphone name pattern matching."""
    assert is_headphone_name("Headset") == True, "Headset should match"
    assert is_headphone_name("Bluetooth Headset") == True, "Bluetooth Headset should match"
    assert is_headphone_name("") == False, "Empty name should not match"


def test_classify_speaker_terminal():
    """Classification with speaker terminal type."""
    result = classify_device(
        terminal_type=TERMINAL_SPEAKER,
        transport="builtin",
        name="Built-in Audio",
    )
    assert result == DeviceClass.SPEAKER, f"Expected SPEAKER, got {result}"


def test_classify_headphone_terminal():
    """Classification with headphone terminal type."""
    result = classify_device(
        terminal_type=TERMINAL_HEADPHONE,
        transport="builtin",
        name="Headphones",
    )
    assert result == DeviceClass.HEADPHONE, f"Expected HEADPHONE, got {result}"


def test_classify_bluetooth_speaker_name_override():
    """
    KEY TEST: Bluetooth speaker with name that matches speaker patterns.
    This is the core fix for issue #9253: EDIFIER R1280DBs should be classified
    as SPEAKER even though macOS reports it as headphones via Bluetooth.
    """
    # EDIFIER R1280DBs: macOS reports terminal type hdph (headphones) + transport blue (Bluetooth)
    # Without the name override, it would be classified as HEADPHONE (wrong!)
    result = classify_device(
        terminal_type=TERMINAL_HEADPHONE,   # macOS reports this as headphones
        transport=TERMINAL_BLUETOOTH,       # via Bluetooth
        name="EDIFIER R1280DBs",            # but name matches speaker pattern
    )
    assert result == DeviceClass.SPEAKER, \
        f"EDIFIER R1280DBs should be SPEAKER, got {result} - this is the #9253 fix!"
    

def test_classify_bluetooth_headphone_no_override():
    """
    Bluetooth device with name that doesn't match speaker patterns,
    should be classified as HEADPHONE when terminal type says so.
    """
    result = classify_device(
        terminal_type=TERMINAL_HEADPHONE,
        transport=TERMINAL_BLUETOOTH,
        name="Generic Headphones",
    )
    assert result == DeviceClass.HEADPHONE, \
        f"Generic Headphones should be HEADPHONE, got {result}"


def test_classify_unknown_device():
    """Unknown device should fallback gracefully."""
    result = classify_device(
        terminal_type="unknown",
        transport="unknown",
        name="Unknown Device",
    )
    assert result == DeviceClass.UNKNOWN, f"Unknown device should be UNKNOWN, got {result}"


def test_all_device_classifications():
    """Run comprehensive classification tests."""
    test_cases = [
        # (terminal_type, transport, name, expected)
        (TERMINAL_SPEAKER, "builtin", "Built-in Speakers", DeviceClass.SPEAKER),
        (TERMINAL_HEADPHONE, "builtin", "Headphones", DeviceClass.HEADPHONE),
        (TERMINAL_HEADPHONE, TERMINAL_BLUETOOTH, "EDIFIER R1280DBs", DeviceClass.SPEAKER),
        (TERMINAL_HEADPHONE, TERMINAL_BLUETOOTH, "Generic Headphones", DeviceClass.HEADPHONE),
        (TERMINAL_SPEAKER, TERMINAL_BLUETOOTH, "JBL Speaker", DeviceClass.SPEAKER),
        ("unknown", "unknown", "Unknown", DeviceClass.UNKNOWN),
    ]
    
    for terminal, transport, name, expected in test_cases:
        result = classify_device(terminal, transport, name)
        assert result == expected, \
            f"For terminal={terminal!r}, transport={transport!r}, name={name!r}: "
            f"expected {expected}, got {result}"
    
    print("All classification tests passed!")


if __name__ == "__main__":
    test_is_speaker_name()
    test_is_headphone_name()
    test_classify_speaker_terminal()
    test_classify_headphone_terminal()
    test_classify_bluetooth_speaker_name_override()  # THE #9253 FIX
    test_classify_bluetooth_headphone_no_override()
    test_classify_unknown_device()
    test_all_device_classifications()
    print("\nAll tests passed!")
