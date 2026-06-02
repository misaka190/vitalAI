# SEgroupwork

## Gemini image reasoning

The model service can combine the local CNN-Transformer result with Gemini image reasoning.

1. Copy `.env.local.example` to `.env.local`.
2. Set `GEMINI_API_KEY` to your Gemini API key.
3. Optionally change `GEMINI_MODEL`; the default is `gemini-3.5-flash`.
4. Start the full app from `Frontend` with `npm run dev:full`.

The API key is read only by `model_service.py` and is not sent to the browser.

### Throughput settings

- `GEMINI_REVIEW_MODE=uncertain` only sends uncertain local-model cases to Gemini. Use `all` for every image or `off` for local-only throughput.
- `GEMINI_MAX_WORKERS=3` limits concurrent Gemini requests to avoid rate-limit spikes.
- `LOCAL_BATCH_SIZE=8` controls local PyTorch batch inference size.
- `GEMINI_IMAGE_MAX_SIDE=768` and `GEMINI_IMAGE_JPEG_QUALITY=82` reduce upload payload size.
- `POST /api/diagnose-batch` accepts multiple multipart `images` fields and returns one result per image.
