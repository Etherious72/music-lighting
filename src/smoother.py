from __future__ import annotations


class EmaSmoother:
    def __init__(self, alpha: float = 0.35) -> None:
        self.alpha = alpha
        self._rgb = None
        self._brightness = None

    def smooth_rgb(self, r: float, g: float, b: float) -> tuple[float, float, float]:
        if self._rgb is None:
            self._rgb = (r, g, b)
            return self._rgb
        pr, pg, pb = self._rgb
        nr = self.alpha * r + (1.0 - self.alpha) * pr
        ng = self.alpha * g + (1.0 - self.alpha) * pg
        nb = self.alpha * b + (1.0 - self.alpha) * pb
        self._rgb = (nr, ng, nb)
        return self._rgb

    def smooth_brightness(self, brightness: float, step_limit: float = 0.08) -> float:
        if self._brightness is None:
            self._brightness = brightness
            return brightness
        target = self.alpha * brightness + (1.0 - self.alpha) * self._brightness
        delta = max(-step_limit, min(step_limit, target - self._brightness))
        self._brightness = self._brightness + delta
        return self._brightness
