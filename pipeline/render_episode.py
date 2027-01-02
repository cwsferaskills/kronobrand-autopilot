#!/usr/bin/env python3
"""
render_episode.py — Motor de Renderizado 2.5D/3D de Proyecto KronoBrand ($0.00 USD).
- Locución gratuita: edge-tts (es-MX-JorgeNeural / en-US-AndrewNeural) en la nube,
  con fallback automático a voz nativa macOS (say + afconvert) en entornos locales offline.
- Música ambiental y pulsos cronográficos 100% procedimentales en Python puro (cero copyright).
- Renderizado frame-by-frame 1080x1920 (Short) o 1920x1080 (Largo) con Alter Ego Narrador 2.5D
  de 5 vistas, Avatar 3D Principal, cortes técnicos 3D y Zona Segura 9:16 estricta.
- Empaquetado H.264 + AAC con FFmpeg (GitHub Actions / Linux) o AVFoundation nativo (macOS local).
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any, Dict, List, Tuple

from _pure_mp4_muxer import mux_jpegs_and_wav_to_mp4
from narrator_25d_engine import Narrator25DEngine
from visual_3d_cutaway import (
    compose_frame,
    create_themed_backdrop,
    generate_thumbnail,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
PIPELINE_DIR = Path(__file__).resolve().parent


async def _edge_tts_to_file(text: str, voice: str, out_mp3: Path, rate: str = "+10%") -> None:
    import edge_tts  # type: ignore

    # Crisp high-retention documentary cadence (auto-tuned by analytics_planner adaptive_controls!)
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch="-2Hz")
    await communicate.save(str(out_mp3))


def _generate_offline_cadence_wav(text: str, out_wav: Path) -> float:
    """
    Offline local fallback when edge-tts and macOS SpeechSynthesis XPC are unavailable
    in sandbox: generates a clean timed speech-cadence guide track matching natural
    Spanish narration pace (~2.6 words/sec) so visual beats and captions stay 100% synced.
    """
    sr = 44100
    words = [w for w in text.split() if w.strip()]
    dur = max(3.5, len(words) / 2.45)
    total = int(sr * dur)
    buf = bytearray(total * 2)
    two_pi = math.tau
    word_dur = dur / max(1, len(words))

    for i in range(total):
        t = i / float(sr)
        w_idx = min(len(words) - 1, int(t / word_dur))
        local_t = (t % word_dur) / word_dur
        # Soft syllabic envelope per word
        env = math.sin(math.pi * min(1.0, local_t / 0.85)) if local_t < 0.85 else 0.0
        f0 = 135.0 + (w_idx % 5) * 11.0
        sig = (
            0.55 * math.sin(two_pi * f0 * t)
            + 0.30 * math.sin(two_pi * (f0 * 2.0) * t)
            + 0.15 * math.sin(two_pi * (f0 * 3.0) * t)
        ) * env * 0.28
        val = max(-32768, min(32767, int(sig * 32767)))
        struct.pack_into("<h", buf, i * 2, val)

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(buf))
    return dur


def synthesize_beat_wav(text: str, voice: str, out_wav: Path, rate: str = "+10%") -> float:
    """
    Synthesizes speech to 44.1kHz 16-bit mono WAV and returns duration in seconds.
    Prefers edge-tts + ffmpeg (Cloud 24/7); falls back to macOS 'say' + 'afconvert',
    and finally to a timed cadence guide track when running inside an offline sandbox.
    """
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_bin = shutil.which("ffmpeg")
    min_expected_sec = max(1.4, len(text.split()) / 4.8)

    # 1. Try edge-tts (Cloud 24/7 / online)
    if ffmpeg_bin:
        try:
            mp3_tmp = out_wav.with_suffix(".mp3")
            asyncio.run(_edge_tts_to_file(text, voice, mp3_tmp, rate=rate))
            subprocess.run(
                [
                    ffmpeg_bin,
                    "-y",
                    "-i",
                    str(mp3_tmp),
                    "-ac",
                    "1",
                    "-ar",
                    "44100",
                    "-sample_fmt",
                    "s16",
                    str(out_wav),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            mp3_tmp.unlink(missing_ok=True)
            dur = _wav_duration(out_wav)
            if dur >= min_expected_sec:
                return dur
        except Exception:
            pass

    # 2. Fallback: macOS native 'say' + 'afconvert'
    if shutil.which("say") and shutil.which("afconvert"):
        try:
            aiff_tmp = out_wav.with_suffix(".aiff")
            local_voice = "Paulina" if voice.startswith("es") else "Samantha"
            subprocess.run(
                ["say", "-v", local_voice, "-r", "185", "-o", str(aiff_tmp), text],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            subprocess.run(
                ["afconvert", "-f", "WAVE", "-d", "LEI16@44100", "-c", "1", str(aiff_tmp), str(out_wav)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            aiff_tmp.unlink(missing_ok=True)
            dur = _wav_duration(out_wav)
            if dur >= min_expected_sec:
                return dur
        except Exception:
            pass

    # 3. Offline sandbox fallback: timed cadence guide track
    return _generate_offline_cadence_wav(text, out_wav)


def _wav_duration(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def _read_wav_mono_samples(wav_path: Path) -> Tuple[int, List[int]]:
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        n = wf.getnframes()
        raw = wf.readframes(n)
        samples = list(struct.unpack(f"<{n}h", raw))
    return sr, samples


def mix_voice_and_procedural_score(
    beat_wavs: List[Path],
    output_wav: Path,
    beat_gap_sec: float = 0.24,
    beats_meta: List[Dict[str, Any]] | None = None,
) -> Tuple[float, List[Tuple[float, float]]]:
    """
    Studio Documentary Audio Engine ($0.00 USD, pure Python + FFmpeg mastering):
    - 4-chord cinematic progression (Dm -> Bb -> F -> A7) with warm sub-bass & dynamic chrono-tick
      that intensifies subtly during twist/climax beats.
    - Synchronized SFX:
      * Hook bass drop impact at t=0.00s (scroll-stopper punch).
      * Filtered transition whoosh on every scene cut.
      * Climax tension riser + bright reveal chime on twist beats.
    - Automatic real-time voice sidechain ducking (-7 dB under active speech, lifts on pauses).
    """
    sr = 44100
    gap_samples = int(sr * beat_gap_sec)
    voice_track: List[int] = []
    timings: List[Tuple[float, float]] = []

    cursor = 0
    for idx, wav_path in enumerate(beat_wavs):
        _, samples = _read_wav_mono_samples(wav_path)
        start_s = cursor / float(sr)
        voice_track.extend(samples)
        cursor += len(samples)
        end_s = cursor / float(sr)
        timings.append((start_s, end_s))
        if idx < len(beat_wavs) - 1:
            voice_track.extend([0] * gap_samples)
            cursor += gap_samples

    tail_samples = int(sr * 0.45)
    voice_track.extend([0] * tail_samples)
    total_samples = len(voice_track)
    total_sec = total_samples / float(sr)

    max_v = max((abs(s) for s in voice_track), default=1)
    v_gain = (27200.0 / float(max_v)) if max_v > 0 else 1.0

    # Pre-index beat cut timestamps & twist timestamps for crisp SFX injection
    cut_times = [st for st, _ in timings[1:]]
    twist_times: List[float] = []
    if beats_meta:
        for idx, meta in enumerate(beats_meta):
            if idx < len(timings) and meta.get("role") == "twist":
                twist_times.append(timings[idx][0])
                break

    # 4-chord cinematic documentary progression (each chord lasts 4.0s)
    chords = [
        (73.42, 146.83, 174.61, 220.00),  # D minor
        (58.27, 116.54, 146.83, 174.61),  # Bb major
        (87.31, 174.61, 220.00, 261.63),  # F major
        (55.00, 110.00, 138.59, 164.81),  # A major / tension
    ]

    # Deterministic lightweight pseudo-noise generator for silky transition whooshes
    rng_state = 1234567
    mixed = bytearray(total_samples * 2)
    two_pi = math.tau
    env_voice = 0.0
    lpf_noise = 0.0

    for i in range(total_samples):
        t = i / float(sr)
        v_raw = voice_track[i] * v_gain
        v_abs = abs(v_raw) / 32768.0
        # Fast attack / smooth release sidechain envelope follower
        if v_abs > env_voice:
            env_voice = 0.92 * env_voice + 0.08 * v_abs
        else:
            env_voice = 0.9992 * env_voice + 0.0008 * v_abs
        duck = max(0.36, 1.0 - min(1.0, env_voice * 3.8) * 0.64)

        # 1. Cinematic 4-chord warm documentary pad + sub-bass
        chord_idx = int(t / 4.0) % len(chords)
        f_sub, f1, f2, f3 = chords[chord_idx]
        swell = 0.78 + 0.22 * math.sin(two_pi * 0.25 * t)
        pad = (
            0.34 * math.sin(two_pi * f_sub * t)
            + 0.30 * math.sin(two_pi * f1 * t)
            + 0.22 * math.sin(two_pi * f2 * t)
            + 0.14 * math.sin(two_pi * f3 * t)
        ) * swell

        # 2. Rhythmic chrono-tick pulse (tightens near climax)
        in_twist = any(t >= tw for tw in twist_times)
        tick_step = 0.25 if in_twist else 0.5
        tick_phase = t % tick_step
        tick_freq = 1040.0 if (int(t / tick_step) % 2 == 0) else 780.0
        tick = math.sin(two_pi * tick_freq * tick_phase) * math.exp(-tick_phase * 58.0) * 0.32

        # 3. Synchronized Documentary SFX (Hook Impact + Scene Whooshes + Climax Riser/Chime)
        sfx = 0.0
        # Hook bass drop punch at t=0.00..0.38s
        if t < 0.38:
            f_drop = 92.0 - 54.0 * (t / 0.38)
            sfx += math.sin(two_pi * f_drop * t) * math.exp(-t * 8.5) * 3200.0

        # Transition whoosh on every scene cut (-0.08s .. +0.18s)
        for ct in cut_times:
            dt = t - ct
            if -0.08 <= dt <= 0.18:
                rng_state = (1103515245 * rng_state + 12345) & 0x7FFFFFFF
                white = ((rng_state / 1073741824.0) - 1.0)
                w_env = math.sin(math.pi * ((dt + 0.08) / 0.26))
                alpha_f = 0.04 + 0.18 * w_env
                lpf_noise = lpf_noise + alpha_f * (white - lpf_noise)
                sfx += lpf_noise * w_env * 2400.0
                break

        # Climax tension riser (-1.1s .. 0.0s) + reveal chime (0.0s .. +0.55s)
        for tw in twist_times:
            dt = t - tw
            if -1.1 <= dt < 0.0:
                prog = (dt + 1.1) / 1.1
                f_rise = 160.0 + 520.0 * (prog * prog)
                sfx += math.sin(two_pi * f_rise * t) * (prog * prog) * 1450.0
            elif 0.0 <= dt <= 0.55:
                chime = (
                    0.55 * math.sin(two_pi * 587.33 * dt)
                    + 0.45 * math.sin(two_pi * 880.00 * dt)
                ) * math.exp(-dt * 6.0)
                sfx += chime * 2600.0

        # Global fade-in / fade-out
        env = 1.0
        if t < 0.25:
            env = t / 0.25
        elif t > total_sec - 0.35:
            env = max(0.0, (total_sec - t) / 0.35)

        bg = (pad * 1950.0 + tick * 1150.0) * duck * env + sfx * env
        val = int(v_raw + bg)
        if val > 32767:
            val = 32767
        elif val < -32768:
            val = -32768
        struct.pack_into("<h", mixed, i * 2, val)

    output_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(mixed))

    return total_sec, timings


def render_episode(
    script_path: Path,
    output_dir: Path,
    fps: int = 24,
) -> Dict[str, Any]:
    with script_path.open("r", encoding="utf-8") as fh:
        script = json.load(fh)

    mode = script.get("mode", "short")
    is_short = mode == "short"
    width, height = (1080, 1920) if is_short else (1920, 1080)
    # Fast cloud rendering for 3-10 min 16:9 documentaries (6fps input -> 24fps H.264 output via FFmpeg)
    effective_fps = fps if is_short else min(fps, 6)

    build_dir = output_dir / "build"
    frames_dir = build_dir / "frames"
    audio_dir = build_dir / "audio"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True, exist_ok=True)
    audio_dir.mkdir(parents=True, exist_ok=True)

    # 1. Read closed-loop adaptive controls from strategy/daily_growth_plan.json (auto-tunes pace & pauses!)
    plan_path = ROOT_DIR / "strategy" / "daily_growth_plan.json"
    voice_rate = "+10%" if is_short else "+4%"
    beat_gap_sec = 0.12 if is_short else 0.22
    if is_short and plan_path.exists():
        try:
            plan_data = json.loads(plan_path.read_text(encoding="utf-8"))
            ac = plan_data.get("adaptive_controls", {})
            if ac.get("voice_rate"):
                voice_rate = str(ac["voice_rate"])
            if ac.get("beat_gap_sec") is not None:
                beat_gap_sec = float(ac["beat_gap_sec"])
        except Exception:
            pass

    # Synthesize voiceover per beat with adaptive viral cadence
    voice = script.get("voice", "es-MX-JorgeNeural")
    beat_wavs: List[Path] = []
    for beat in script["beats"]:
        b_wav = audio_dir / f"{beat['id']}.wav"
        synthesize_beat_wav(beat["narration"], voice, b_wav, rate=voice_rate)
        beat_wavs.append(b_wav)

    master_wav = build_dir / "master_audio.wav"
    total_sec, timings = mix_voice_and_procedural_score(
        beat_wavs, master_wav, beat_gap_sec=beat_gap_sec, beats_meta=script.get("beats", [])
    )

    # 2. Initialize Dual Identity engines (5-view Narrator 2.5D + Avatar 3D Principal)
    narrator_engine = Narrator25DEngine()
    avatar_badge = narrator_engine.get_avatar_badge(diameter=134 if is_short else 150)

    # Pre-render backdrop per beat using each beat's exact in_world_plate
    theme = script.get("visual_theme", "dusk_harbor")
    backdrops = {
        beat["id"]: create_themed_backdrop(
            width,
            height,
            theme,
            beat.get("scene_type", "museum_prop_showcase"),
            plate_text=beat.get("in_world_plate", ""),
        )
        for beat in script["beats"]
    }

    # 3. Render frame-by-frame sequence
    total_frames = max(1, int(round(total_sec * effective_fps)))
    for f_idx in range(total_frames):
        t = f_idx / float(effective_fps)
        # Locate active beat
        active_i = len(timings) - 1
        for i, (st, en) in enumerate(timings):
            if t <= en + 0.14 or i == len(timings) - 1:
                active_i = i
                break
        beat = script["beats"][active_i]
        st, en = timings[active_i]
        beat_dur = max(0.1, en - st)
        beat_prog = max(0.0, min(1.0, (t - st) / beat_dur))
        global_prog = f_idx / float(max(1, total_frames - 1))

        img = compose_frame(
            backdrops[beat["id"]],
            narrator_engine,
            avatar_badge,
            script,
            beat,
            beat_prog,
            global_prog,
        )
        img.save(frames_dir / f"frame_{f_idx + 1:06d}.jpg", "JPEG", quality=90)

    # 4. Mux frames + audio into final MP4
    ep_slug = f"ep{script['episode_id']}_{script['brand'].lower().replace(' ', '_')}_{mode}"
    final_mp4 = output_dir / f"{ep_slug}.mp4"
    ffmpeg_bin = shutil.which("ffmpeg")

    if ffmpeg_bin:
        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-framerate",
                str(effective_fps),
                "-i",
                str(frames_dir / "frame_%06d.jpg"),
                "-i",
                str(master_wav),
                "-r",
                "24",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-preset",
                "medium",
                "-crf",
                "20",
                "-af",
                "highpass=f=70,equalizer=f=240:t=q:w=1.2:g=2.0,equalizer=f=3400:t=q:w=1.4:g=2.5,acompressor=threshold=-18dB:ratio=2.8:attack=5:release=65:makeup=1.5,loudnorm=I=-15:TP=-1.5:LRA=9",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-movflags",
                "+faststart",
                "-shortest",
                str(final_mp4),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        mux_jpegs_and_wav_to_mp4(
            frames_dir=frames_dir,
            wav_path=master_wav,
            output_mp4=final_mp4,
            width=width,
            height=height,
            fps=effective_fps,
        )

    # 5. Generate YouTube Thumbnail
    thumb_path = output_dir / f"{ep_slug}_thumbnail.jpg"
    generate_thumbnail(script, narrator_engine, thumb_path, mode=mode)

    # Clean up intermediate JPG frames to keep workspace tidy
    shutil.rmtree(frames_dir, ignore_errors=True)

    meta = {
        "episode_id": script["episode_id"],
        "brand": script["brand"],
        "mode": mode,
        "video_path": str(final_mp4),
        "thumbnail_path": str(thumb_path),
        "script_path": str(script_path),
        "duration_sec": round(total_sec, 2),
        "resolution": f"{width}x{height}",
        "fps": fps,
        "encoder": "ffmpeg" if ffmpeg_bin else "pure_python_isobmff",
    }
    meta_path = output_dir / "render_meta.json"
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return meta


def main() -> None:
    parser = argparse.ArgumentParser(description="KronoBrand Episode Renderer")
    parser.add_argument("--script", required=True, help="Ruta al script JSON")
    parser.add_argument("--out-dir", required=True, help="Carpeta de salida")
    parser.add_argument("--fps", type=int, default=24)
    args = parser.parse_args()

    meta = render_episode(Path(args.script), Path(args.out_dir), fps=args.fps)
    print(json.dumps(meta, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
