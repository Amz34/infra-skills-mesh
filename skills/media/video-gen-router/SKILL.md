---
name: video-gen-router
description: Unified video generation skill for Antigravity and Telegram bots (@AzGem_Bot). Routes video requests free-first across Hugging Face ZeroGPU Spaces, Google Flow Pro (gflow), Vertex AI Veo 3 (veo-gen), and local zero-cost motion MP4 fallback with async Telegram delivery.
---

# Unified Video Generation Router (`video-gen`)

Use this skill whenever the user or a Telegram bot asks to generate a video, AI clip, reel, or MP4 animation.

## Execution Lanes (Free-First Auto-Routing)

1. **`hf_free` (Default Free AI Video):** Hugging Face ZeroGPU Spaces (`hysts/zeroscope-v2`, `Wan-AI/Wan2.2-T2V-A14B`, `Lightricks/ltx-video-distilled`, `Wan-AI/Wan2.1`) via `gradio_client`. Zero API cost.
2. **`gflow` (Google Flow Pro Account):** `/home/ubuntu/.local/bin/gflow` (uses Google AI Pro Flow credits; live Flow tab also monitored on Chrome `:9333`).
3. **`local_motion` (Zero-Cost Local Fallback):** `/home/ubuntu/ops/scripts/animation_skills_engine.py` / `ffmpeg` MP4 render.
*(Note: Vertex AI Veo 3 / GCP Lane 3 is permanently disabled to protect GCP credits.)*

## MCP Tools (`video-gen` & `gflow`)

When calling via MCP (`video-gen`):
- `video_gen_status()` — Check readiness of all 4 lanes, Flow CDP tab, Telegram, and WhatsApp Cloud API.
- `video_gen_create(description, backend="auto", duration=5, aspect_ratio="16:9", async_mode=True, send_telegram=False, send_whatsapp=False, wa_to="", caption="")` — Start video generation.
- `video_gen_job_status(job_id)` — Poll background job state, `ffprobe` verification, and Telegram/WhatsApp dispatch status.
- `video_gen_send_telegram(file_path, caption="")` — Send any MP4 directly to `@AzGem_Bot`.
- `video_gen_send_whatsapp(file_path, to, caption="")` — Send any MP4 via Meta WhatsApp Cloud API.

## Telegram Bot CLI Usage (Async + Auto-Send)

For Telegram bots (`@AzGem_Bot`, `argon-tg-bridge`, `hermes-gateway`), always use `--async --send-telegram` so the bot replies immediately without timing out and auto-delivers the verified MP4 when complete:

```bash
/home/ubuntu/.local/bin/video-gen --create --async --send-telegram \
  --description "A futuristic solar microgrid at sunset, cinematic 4k" \
  --backend auto --duration 5 --aspect-ratio 16:9
```

Check job status anytime:
```bash
/home/ubuntu/.local/bin/video-gen --job-status <job_id>
```
