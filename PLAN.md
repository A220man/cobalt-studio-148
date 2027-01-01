# Product development plan

Each round completes one feature or repair. Future items are planned, not implemented claims.

## Current round

audio-device-classification

## Roadmap

### audio-device-classification — Audio device classification (headphone vs speaker)

Status: done

Acceptance:
- Classify audio devices as headphone or speaker based on Core Audio properties
- Handle Bluetooth devices that report as headphones but are speakers (e.g., EDIFIER R1280DBs)
- Provide override mechanism for ambiguous device classifications

Implementation: `api/audio_device.py - FastAPI endpoint for device classification`, `shared/const.py - Device type constants and classification rules`

Tests: `test_audio_device.py - Unit tests for classification logic (7 tests passed)`

