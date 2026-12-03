# ai33pro API notes (from the docs the user pasted, 2026-12-02)

Base URL `https://api.ai33.pro`. Auth header: `xi-api-key: <key>`. The key lives only in `.env` (`AI33_API_KEY=`), never in code or chat.
All jobs are async: the POST returns `task_id`; poll `GET /v1/task/{task_id}` until `status` is `done` (or use `receive_url` webhook; we poll).

## Text to speech (v3) — the voice-over
`POST /v3/text-to-speech`, multipart FormData:
- `text` (required, max 1,000,000 chars; we still chunk for safety and caching)
- `voice_id` (required, prefixed: `elevenlabs_`, `minimax_`, `clone_`, `edge_`, `kokoro_`, `vbee_`, `fishaudio_`)
- `speed` 0.5–1.5 (default 1)
- `with_transcript` bool (default false) — may give word timing; otherwise we align locally with faster_whisper
- `file_name`, `receive_url`, `pronunciation_dictionary_id` (optional)
Returns `{success, task_id}`.

## Dialogue (v3)
`POST /v3/text-to-speech/dialogue`: `text` with `A>`, `B>`, `C>` labels; `speakers` JSON array `[{voice_id, speed?}]` (min 2);
`delay` 0–5 s; `with_transcript`; `pronunciation_dictionary_id`. Useful for sceptic/character voices.

## Voice library
`GET /v3/voices?provider=<p>&language=&gender=&search=&page=&page_size=` (provider required; page_size max 100).
Returns `data[]` with `voice_id` (already prefixed), `name`, `language`, `gender`, `tags`, `preview_url`.

## Clone voice
`POST /v3/text-to-speech/voice-clone` (`voice_name`, `audio_file` ≤10 MB) → `data.voice_id`; use as `clone_<id>`.
`DELETE /v3/text-to-speech/voice-clone/{id}`.

## Pronunciation dictionary (for Hebrew/Greek words, names)
`POST /v3/dictionaries` JSON `{name, rules:[{from, to, matchType:"word"|"contains", caseSensitive}]}` → `dictionary.id`.
Also `GET /v3/dictionaries`, `GET|PUT|DELETE /v3/dictionaries/:id`, `POST /v3/dictionaries/preview {text, rules}`.
Pass the id as `pronunciation_dictionary_id`; only audio changes.

## Sound effects
`POST /v1/task/sound-effect` JSON `{text (≤450), duration_seconds 0.5–30|null, prompt_influence 0–1, loop, model_id:"eleven_text_to_sound_v3"}`.
Cost: auto duration 300 credits; fixed = 60 credits/s (min 60). Result `metadata.output_uri`.
Plan: generate a small SFX library once (pop, whoosh, paper, typing, thud…), cache, reuse every video.

## Music (Suno)
`POST /v1s/task/music-generation` JSON. Simple: `{create_mode:"simple", gpt_description_prompt (1–500), make_instrumental:true}`.
Custom: `{create_mode:"custom", title, lyrics|tags, vocal_gender}`. Poll the task; `metadata.audio_url`, `all_audio_urls`,
`suno_result.clips[].duration`. Example cost seen: 3600 credits. Plan: a few instrumental beds per mood, cached and reused.

## Others (probably not needed)
Speech to text `POST /v1/task/speech-to-text` (we use local faster_whisper instead, free).
Voice changer `POST /v1/task/voice-changer`; voice isolate `POST /v1/task/voice-isolate`;
dubbing `POST /v3/text-to-speech/dubbing` (cost `ceil((ceil(min×1000)×1.15)×2)`).
