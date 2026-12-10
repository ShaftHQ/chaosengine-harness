# Concurrency, Performance & Uncropped PTY/tmux Streaming

Measure first; fix bottleneck only.

## Rules

- Shared mutable state requires synchronization; prefer immutability.
- Timeouts on all waits; bounded queues.
- Profile before optimizing; target hot path.
- Cache with explicit invalidation and TTL.

## Failure modes

- Premature optimization.
- Race conditions (check-then-act).
- Unbounded concurrency.
- Cache stampede.

## Checklist

- [ ] Profile captured
- [ ] Bottleneck identified
- [ ] Concurrency bounded
- [ ] Regression benchmark added
- [ ] Full-history PTY tap verified against 200-line bursts (no frame-coalesced cropping)

## Uncropped Full-History PTY & `tmux` Streaming (`capture-pane` + `pipe-pane`)

`tmux attach-session` emulates a fixed `rows x cols` VT100 screen grid and coalesces rapid scrolled-past frames on client TTYs. Streaming `attach-session` stdout to a remote or mobile terminal buffer silently crops intermediate lines of fast 80-200+ line CLI bursts (`--help`, stack traces, compiler logs) that scroll past the viewport inside a single redraw window.

1. **Replay styled scrollback on attach:** capture existing ANSI-colored history without soft-wrap splitting via `tmux capture-pane -e -J -p -S -15000 -t <session>`.
2. **Tap uncoalesced live PTY bytes:** stream raw pane output before VT100 screen-diff coalescing via `tmux pipe-pane -O -t <session> 'cat >> "$FIFO_PATH"'`, where `$FIFO_PATH` is a per-session `0600` FIFO (`mkfifo -m 0600`) under `$XDG_RUNTIME_DIR` drained asynchronously with bounded ring-buffer backpressure.
3. **Keep desktop GUI co-attached:** because `pipe-pane -O` taps output non-invasively without stealing exclusive PTY control, a local headed terminal (`gnome-terminal -- tmux attach-session -t <session>`) and a remote E2EE mobile/web client stay simultaneously attached with lossless scrollback parity.
