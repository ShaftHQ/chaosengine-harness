# 8. Security by Design

Trust boundaries first; STRIDE-lite.

## Rules

- Identify trust boundaries; data crossing needs validation.
- Least privilege for services, users, DB roles.
- Secrets in vault; never in code or logs.
- AuthN/Z at boundary; never rely on client.
- Input validation at edges; output encoding by context.

## STRIDE-lite

| Threat | Mitigation |
| --- | --- |
| Spoofing | Strong auth, MFA |
| Tampering | Integrity checks, signed tokens |
| Repudiation | Audit log |
| Info disclosure | Least privilege, encryption |
| DoS | Rate limit, quotas |
| Elevation | RBAC, sandbox |

## Failure modes

- Secret in repo/log.
- IDOR (no ownership check).
- SSRF (unvalidated URL).
- Overly broad service account.

## Checklist

- [ ] Threat model written
- [ ] Secrets scanned in CI
- [ ] AuthZ on every endpoint
- [ ] Dependency audit green
