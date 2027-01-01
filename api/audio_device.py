# api/audio_device.py - FastAPI endpoints for audio device classification

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from shared.const import classify_device, DeviceClass, is_speaker_name, is_headphone_name

router = APIRouter(prefix="/audio-device", tags=["audio-device"])


class DeviceInfo(BaseModel):
    """Input: audio device information from Core Audio."""
    terminal_type: str = Field(
        ..., description="Core Audio stream terminal type (hdph=headphones, hphd=speakers)"
    )
    transport: str = Field(
        ..., description="Transport type (blue=Bluetooth, builtin=built-in)"
    )
    name: str = Field(..., description="Human-readable device name")


class ClassificationResult(BaseModel):
    """Output: device classification result."""
    device_class: str = Field(
        ..., description="Device classification: headphone, speaker, or unknown"
    )
    is_headphone: bool
    is_speaker: bool
    reasoning: str = Field(
        ..., description="Explanation of classification logic"
    )


def _classify_to_result(info: DeviceInfo) -> ClassificationResult:
    """Internal: classify device and convert to API result."""
    result = classify_device(
        terminal_type=info.terminal_type,
        transport=info.transport,
        name=info.name,
    )
    
    is_headphone = result == DeviceClass.HEADPHONE
    is_speaker = result == DeviceClass.SPEAKER
    
    # Build reasoning string
    parts = []
    if is_speaker_name(info.name):
        parts.append(f"name '{info.name}' matches speaker pattern")
    if info.terminal_type == "hdph":
        parts.append(f"terminal type is headphones (hdph)")
    if info.transport == "blue":
        parts.append(f"transport is Bluetooth")
    if len(parts) == 0:
        parts.append("default classification")
    
    reasoning = "; ".join(parts)
    
    return ClassificationResult(
        device_class=result.value,
        is_headphone=is_headphone,
        is_speaker=is_speaker,
        reasoning=reasoning,
    )


@router.post("/classify", response_model=ClassificationResult)
async def classify_device_endpoint(info: DeviceInfo):
    """
    Classify an audio device as headphone or speaker.
    
    Addresses issue #9253: Bluetooth speakers (e.g., EDIFIER R1280DBs)
    detected as headphones on macOS, causing echo cancellation to be disabled.
    """
    return _classify_to_result(info)


@router.get("/status")
async def status():
    """Health check endpoint."""
    return {"status": "ok", "service": "audio-device-classification"}
