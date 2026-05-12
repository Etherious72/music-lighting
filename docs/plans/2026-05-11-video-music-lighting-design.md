# Video-Music Lighting Timeline Design

## 1) Goal

Build an offline pipeline that takes a video and a music track, then outputs a lighting timeline that can later be adapted to different LED ecosystems.

Confirmed scope:

- Use case: ambient entertainment
- Style: automatic mixed modes (`calm`, `groove`, `hype`)
- Time resolution: 10 FPS (100 ms per frame)
- Fusion weight: video 70% + audio 30%
- Output formats: `JSON` and `CSV`
- YAGNI: no realtime mode, no multi-zone control, no direct hardware protocol in v1

## 2) Recommended Approach

Adopt an offline-first architecture with a canonical timeline format.

Why this approach:

- Fastest path to a stable and usable v1
- Hardware-agnostic output avoids lock-in before device purchase
- Easy to evolve with exporters (WLED/DMX/vendor formats) later

Alternatives considered:

1. Offline generation only (recommended)
2. Offline + preview UI (better UX, higher complexity)
3. Quasi-realtime generation (higher complexity, low current ROI)

## 3) System Architecture

Pipeline stages:

1. `Input Loader`
   - Validate video/audio files and durations
   - Build unified timeline at 10 FPS
2. `Video Color Extractor`
   - Sample every 100 ms
   - Extract dominant color (`RGB`), brightness (`L`), saturation (`S`)
3. `Audio Feature Extractor`
   - Extract per-frame energy, low-frequency intensity, beat pulse
4. `Fusion Engine`
   - Apply 70/30 fusion to generate target color and brightness
5. `Style Mapper`
   - Map to `calm/groove/hype` with segment-aware behavior
6. `Smoother`
   - Apply EMA smoothing and per-frame delta limits to prevent flicker
7. `Exporter`
   - Write `timeline.json` and `timeline.csv`

## 4) Data Contracts

### `timeline.json`

- `meta`
  - `version`
  - `fps`
  - `duration_ms`
  - `weights` (video/audio)
  - `generated_at`
- `frames[]`
  - `t_ms`
  - `r`, `g`, `b`
  - `brightness`
  - `mode`
  - `energy`
- `segments[]` (optional)
  - `start_ms`
  - `end_ms`
  - `mode`

### `timeline.csv`

Columns are 1:1 with `frames[]`:

`t_ms,r,g,b,brightness,mode,energy`

### Validation Rules

- `t_ms` strictly increasing, target step ~100 ms
- `r,g,b` in `[0,255]`
- `brightness` in `[0,1]`
- JSON and CSV frame counts must match

## 5) Core Algorithm Rules

### Time Alignment

- Resample both video and audio features to the same 100 ms grid.

### Fusion

- Use video color as base signal.
- Use audio features as modulation signal (brightness/saturation/light hue offset).
- Keep overall influence at video 70%, audio 30%.

### Auto-Mix Modes

- `calm`: low-energy segments, slower transitions, lower contrast
- `groove`: medium energy, moderate beat response
- `hype`: high energy, stronger dynamics with anti-flicker constraints

Mode transitions use hysteresis (higher enter threshold than exit threshold) to reduce mode chatter.

### Anti-Flicker Controls

- EMA smoothing on RGB and brightness
- Per-frame delta caps (especially brightness)
- Soft-knee compression on audio spikes

## 6) Error Handling and Degradation

- Hard fail on invalid/corrupt input files.
- If audio analysis fails, degrade to video-driven timeline.
- If video sample fails at a frame, carry previous frame with controlled fallback.
- Emit warnings for all degraded paths.

## 7) Testing and Acceptance

### Functional

- Produce both JSON and CSV for valid inputs.
- Ensure frame-count consistency between formats.

### Quality

- No obvious visible flicker.
- High-energy sections show stronger dynamics than calm sections.
- Overall palette follows scene colors.

### Robustness

- Works on short clips, long clips, low-light scenes, and silent sections.

## 8) Non-Goals for v1

- Realtime playback synchronization
- Direct hardware control output
- Multi-zone/per-strip addressing

## 9) Next Step

Create a detailed implementation plan from this design, then execute module-by-module:

- contracts -> extractors -> fusion -> smoothing -> exporters -> validation tests
