# Azure learning log

Update this file in every module milestone. A log entry should answer:

1. Which architecture problem did this module solve?
2. Which Azure service was introduced?
3. Why was it chosen over an alternative?
4. What code/configuration changed?
5. How was it tested?
6. What does it cost, and how is it cleaned up?

## v1 — Foundation, Entra identity, and dual hosting

**Status:** complete

| Module | Learning applied | Code/configuration | Validation |
|---|---|---|---|
| 1 | Cloud model and Azure resources | Replaced the throwaway sample with Carved Rock | Flask tests |
| 2 | Public access and HTTPS | Caddy reverse proxy and DNS | HTTPS health check |
| 3 | Entra identity and managed identity | OIDC admin flow and Key Vault secret reads | Entra redirect + protected admin route |
| 4 | VM vs App Service compute | Same build deployed to VM and App Service | Health, storefront, and SSO redirect checks on both targets |

## Next entry template

```markdown
## vN — Module XX: <topic>

**Status:** planned | in progress | complete

### Problem
<architecture problem>

### Azure service introduced
<service and scope>

### Decision
<choice, alternatives and trade-off>

### Application changes
- ...

### Infrastructure changes
- ...

### Validation
- ...

### Cost and cleanup
- ...
```
