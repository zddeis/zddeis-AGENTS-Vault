# twilio-phone MCP

Local stdio MCP server (`twilio-phone.py`) that places real phone calls through Twilio Programmable Voice and speaks a text message with TTS. Works from Portugal (Twilio trial supports Portugal; calls in a trial are limited to verified numbers in the sign-up country).

## Scope and status

- Scope: global on this machine (`~/.config/opencode/opencode.jsonc` → `mcp.servers.twilio-phone`).
- Server implementation: `~/.config/opencode/mcp/twilio-phone.py` (Python 3 stdlib only).
- TwiML hub: `~/.config/opencode/mcp/twiml-hub.py` + `~/.local/bin/cloudflared` (Cloudflare quick tunnel) serves per-call TwiML files from `~/.config/twilio-phone/twimls/` with `Content-Type: application/xml`, and stores Gather answers posted to `/gather/<gather_id>` in `~/.config/twilio-phone/gathers/<gather_id>.json`. The MCP server starts the hub on demand and reads the tunnel URL from `~/.config/twilio-phone/tunnel_url.txt`.
- Live wiring: configured; credentials file `~/.config/twilio-phone/credentials.json` (chmod 600) holds account_sid, auth_token, from_number (trial number) and default_to (verified user number). Never put credentials in the vault or project files.

## Prerequisites

- Python 3 (stdlib only, no packages) and `cloudflared` at `~/.local/bin/cloudflared`.
- A Twilio account (trial works; Portugal supported; trial has 75 voice minutes, 30 days, calls only to verified numbers in the sign-up country).
- Account SID + Auth Token from the Twilio Console, the trial `from_number` shown under Communications → Voice → Try out Voice, and the verified `default_to` number.

## Wiring

Global OpenCode V2 shape (`~/.config/opencode/opencode.jsonc`):

```jsonc
{
  "mcp": {
    "servers": {
      "twilio-phone": {
        "type": "local",
        "command": ["python3", "~/.config/opencode/mcp/twilio-phone.py"],
        "cwd": "~",
        "pool": true
      }
    }
  }
}
```

Use the absolute script path in the actual config.

Credentials file `~/.config/twilio-phone/credentials.json` (chmod 600, outside the vault and projects):

```json
{
  "account_sid": "AC...",
  "auth_token": "...",
  "from_number": "+49...",
  "default_to": "+351..."
}
```

Optional env overrides: `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER`, `TWILIO_DEFAULT_TO`, `TWILIO_PHONE_CONFIG`.

T3 registry: not used on this machine (session reads the OpenCode global config directly).

## Tools

- `call_phone({to, message, url?, language?, voice?})` — places a call; speaks `message` via `<Say language="pt-PT" voice="Polly.Ines">` by default. Returns the call SID and status.
- `ask_phone({question, to?, language?, voice?})` — places a call that speaks `question` and listens with `<Gather input="speech dtmf" language="pt-PT">`; returns a `gather_id` and call SID. Spoken/keypad answers POST to the hub `/gather/<gather_id>` endpoint and are saved under `~/.config/twilio-phone/gathers/<gather_id>.json`.
- `wait_for_answer({gather_id, timeout?})` — polls for the answer (default 45s, max 120s) and returns `{answered, speech, digits, confidence}` for continuing work.
- `get_call({call_sid})` — status/duration.
- `list_calls({limit?})` — recent calls.

## Verification / automation flow

- For the popup phone-fallback flow (answer the T3 `question` popup with the phone answer after 30s), see `Rules/rule-phone-fallback.md`.
- Check `opencode mcp list` shows `✓ twilio-phone connected`, and in a session `tools["twilio-phone"].ask_phone` / `wait_for_answer` are available.

## Caveats

- Calls are real and cost money after the trial; trial calls only reach verified numbers in the sign-up country.
- Twilio Limited trial rejects inline `Twiml` parameters (`trial accounts have limited parameter access`) and TwiML Bins are not available on trial; also plain-text pastes fail (Twilio needs `Content-Type: application/xml`). The server serves TwiML from its local hub via a Cloudflare quick tunnel (`trycloudflare.com`). Pass an explicit `url` argument to use your own public TwiML host instead.
- The quick-tunnel URL changes whenever the hub/cloudflared restarts; the MCP server handles this automatically and starts the hub on first call (first call can take ~10-20s). Logs: `~/.config/twilio-phone/hub.log`.
- Twilio uses Programmable Voice TTS + `<Gather>` speech recognition, not a live streaming AI agent (`Stream`/ConversationRelay are blocked on trial); answers are short question → spoken/keypad response → transcript.
- Never commit or store the Auth Token in the vault; it lives only in the chmod-600 credentials file or env vars.

## Remove

1. Remove the `twilio-phone` entry from `mcp.servers` in `~/.config/opencode/opencode.jsonc`.
2. Stop the TwiML hub (`kill $(cat ~/.config/twilio-phone/hub.pid)`), then delete `~/.config/opencode/mcp/twilio-phone.py`, `~/.config/opencode/mcp/twiml-hub.py`, `~/.local/bin/cloudflared`, and `~/.config/twilio-phone/`.
3. Confirm `opencode mcp list` no longer lists `twilio-phone` and its tools are gone.
