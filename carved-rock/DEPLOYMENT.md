# Azure deployment guide

## Version 1 hosting targets

The same Carved Rock build is deployed to:

- VM: Gunicorn behind Caddy HTTPS
- App Service: Linux Python web app on F1

Both targets use the same Entra app registration, Key Vault secrets, and
`/healthz` contract.

## VM

```bash
python3 -m venv /opt/carved-rock/.venv
/opt/carved-rock/.venv/bin/pip install -r /opt/carved-rock/requirements.txt
/opt/carved-rock/.venv/bin/gunicorn \
  --bind 127.0.0.1:8000 \
  --workers 1 \
  --preload \
  --timeout 120 \
  app:app
```

Caddy forwards HTTPS to `127.0.0.1:8000`. The VM systemd service contains
non-secret identifiers plus Key Vault names. The VM managed identity reads:

- `entra-client-secret`
- `flask-session-secret`

The application reads `flask-session-secret` through managed identity when
`SECRET_KEY` is not supplied, allowing sessions to survive process restarts
without storing a Flask session secret in source or process configuration.

## Azure App Service

Set the application startup command to:

```bash
gunicorn --bind=0.0.0.0:8000 --workers 1 --preload --timeout 120 app:app
```

Configure the Python runtime, then zip-deploy the application folder excluding:

- `.venv`
- `.git`
- `instance`
- `__pycache__`
- `*.db`
- `.env`

The App Service managed identity needs `Key Vault Secrets User` on the vault.

## Required settings

```text
SSO_ENABLED=true
ENTRA_TENANT_ID=<tenant-id>
ENTRA_CLIENT_ID=<client-id>
ENTRA_REDIRECT_URI=https://<host>/auth/callback
PUBLIC_BASE_URL=https://<host>
KEY_VAULT_NAME=<vault-name>
KEY_VAULT_SECRET_NAME=entra-client-secret
```

Each host needs its own exact Entra redirect URI.

## Validate

```bash
curl https://<host>/healthz
curl -I https://<host>/admin/dashboard
```

Expected:

- health returns HTTP 200 and JSON version `v1`
- protected admin route redirects to Microsoft Entra
- sign-in returns to the protected admin dashboard
- `/admin/logout` clears the application session

## Rollback

Keep the previous version available as a Git tag and deployment ZIP. Roll back
the application files, restore the matching settings, restart the service, and
repeat the validation commands.

## Cleanup

Stop/deallocate the VM when unused. Delete only the lab-specific resource group
after verifying it contains no resources needed by another module.

For a documented rebuild of the complete environment, use
`infra/recovery/rebuild.ps1`. State capture and teardown are confirmation-gated;
see `infra/recovery/README.md`.
