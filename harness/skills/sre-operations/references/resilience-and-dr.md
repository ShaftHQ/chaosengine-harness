# Resilience, DR, Linger Boot & Desktop GUI Discovery

Survive failure and recover.

## Rules

- Multi-AZ; tested failover.
- Backups with tested restore (RPO/RTO).
- Chaos experiments for critical paths.
- Graceful degradation when deps down.

## Failure modes

- Untested backups.
- Single point of failure.
- No degradation path.

## Checklist

- [ ] RPO/RTO stated
- [ ] Restore tested
- [ ] Failover tested
- [ ] Degradation documented
- [ ] Pre-GUI linger boot & shell recursion guards verified

## User-Service `enable-linger` Boot & `/proc/<pid>/environ` Wayland/X11 Discovery

1. **`systemd --user` + `loginctl enable-linger` pre-GUI lifecycle:** user units in `~/.config/systemd/user/<service>.service` (`WantedBy=default.target`, `Restart=always`) with `loginctl enable-linger "$USER"` start at boot **before** X11/Wayland login, so `DISPLAY`, `WAYLAND_DISPLAY`, and `XAUTHORITY` are unset in the daemon's initial environment.
2. **Dynamic `/proc/<pid>/environ` compositor discovery:** before spawning a headed desktop terminal (`gnome-terminal`, `konsole`, `kitty`) on demand, scan `/proc/[0-9]*/` owned strictly by the same numeric UID (`st_uid == os.getuid()`) for active desktop session processes (`gnome-shell`, `cinnamon`, `plasmashell`, `sway`, `xfce4-session`, `Xwayland`), parse NUL-delimited `/proc/<pid>/environ`, and inject `{DISPLAY, WAYLAND_DISPLAY, XAUTHORITY, DBUS_SESSION_BUS_ADDRESS, XDG_RUNTIME_DIR}` per spawn (degrading cleanly to detached `tmux new-session -d` when headless).
3. **Bidirectional `~/.bashrc` auto-sync recursion guards:** when auto-attaching interactive desktop shells to a managed `tmux` session, require an interactive shell (`case $- in *i*) ;; *) return ;; esac`) and guard with `[ -z "${TMUX:-}" ] && [ -z "${MANAGED_PTY_GUARD:-}" ]` while exporting `MANAGED_PTY_GUARD=1` (e.g. `APP_MANAGED_PTY=1`) inside daemon-spawned panes so shell startup never fork-loops.
