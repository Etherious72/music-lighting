from __future__ import annotations


class ModeState:
    def __init__(self) -> None:
        self.current = "calm"


def map_mode(energy: float, state: ModeState, groove_enter: float, hype_enter: float, hysteresis_delta: float) -> str:
    mode = state.current

    groove_exit = max(0.0, groove_enter - hysteresis_delta)
    hype_exit = max(0.0, hype_enter - hysteresis_delta)

    if mode == "calm":
        if energy >= hype_enter:
            mode = "hype"
        elif energy >= groove_enter:
            mode = "groove"
    elif mode == "groove":
        if energy >= hype_enter:
            mode = "hype"
        elif energy < groove_exit:
            mode = "calm"
    else:
        if energy < hype_exit:
            mode = "groove" if energy >= groove_enter else "calm"

    state.current = mode
    return mode
