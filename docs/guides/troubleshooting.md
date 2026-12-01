# Troubleshooting

## Windows Smart App Control and WDAC

Windows 11 Smart App Control (SAC) and App Control / WDAC policies can block an
unsigned Python child process even when the interpreter itself launches. The
installer reports this as `CE-OS-APP-CONTROL-BLOCKED` and keeps the probe
evidence (`exitCode`, `executable`, `argv`, redacted `stderrTail`) in
`.chaos-engine-state/install-trace.json`, `doctor-failure.json`, and
`failure-report.txt`.

Do not loop on `repair --component`. Install a signed python.org CPython 3.14,
set `UV_PYTHON_PREFERENCE=only-system`, then rerun the same install one-liner:

```powershell
# Windows PowerShell
$env:UV_PYTHON_PREFERENCE = "only-system"
py -3.14 -m pip --version
```

### Release checklist: SAC needs a manual VM check

GitHub `windows-latest` runners do not enforce Smart App Control. The CI job
runs `tests/scripts/test_issue_471_windows_sac.py` to cover space-in-path
projects and a simulated exit-4551 App Control probe, but that is not a real
SAC VM. Before shipping a release, a maintainer must verify the installer on a
real Windows 11 machine with Smart App Control enabled (or an enforcing WDAC
policy) and confirm either a signed system Python succeeds or the run stops
immediately with `CE-OS-APP-CONTROL-BLOCKED` and the signed-Python fix-next.
