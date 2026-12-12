# Part 1 · Fundamentals

![Numericals](assets/numericals.jpeg)

### c. Why not cut 2,000 tokens of recent conversation instead

Cutting 2,000 conversation tokens saves around $0.0006 per reply. But the recent
conversation is lost making story less coherent. Caching cuts cost with zero quality loss; trimming conversation trades away the product's main job. The right move is to cache and trim only what is truly redundant, not to blindly drop recent turns.

## 1.2 Prompt caching — two mistakes that cause silent misses

Caches usually match on an exact prefix of the prompt, so anything that changes the start of the prompt breaks the match for every request. For example:

1. Putting dynamic content before the stable block like a timestamp, request ID, user name or the rolling memory placed ahead of the system prompt
2. Non-determinism inside the stable block. Re-serialising JSON with a different key order, changing whitespace/indentation, a trailing newline, or bumping the model/system-prompt/tool-schema version all change the bytes and silently turn every call into a miss even though the content looks the same.

## 1.3 Empty answers (HTTP 200 but no text)

Detect: Instead of trusting the status code, read the response body and check whether the
assistant text is actually present and is non-empty.

User: Never show a blank bubble. Instead go with "I couldn't generate a reply, let me
try again" and, if it keeps failing even after 3 tries, go with a fallback or "try again" button.

Logs: Record it as a failed generation including request ID, model, finish_reason, token
counts, latency so empty-reply rates can be monitored and analysed.

Retries: Retry a small, bounded number of times (e.g. 3) with exponential backoff
and jitter, ideally nudging the request (lower max_tokens pressure, re-prompt).

## 1.4 Context windows (two reasons not to send all 128k every time)

1. Cost and latency scale with tokens. You pay for every input token on every turn and the model takes longer to respond, sending 128k when 5k would do multiplies the bill and slows every reply, for little to no benefit.
2. More context can mean worse answers. Models attend less reliably to the middle of a very long prompt ("lost in the middle"), so burying the few facts that matter inside 128k of history makes the model more likely to miss or contradict them.
