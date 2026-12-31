# Carved Rock Azure Architect Learning App

A reusable Flask e-commerce application that evolves from a simple VM/Web App
deployment into a fully architected Azure solution, one curriculum module at a
time.

The primary goal is not only to build a storefront. Each version demonstrates
why a specific Azure service is introduced, what architectural problem it
solves, and how the decision changes deployment, security, reliability,
operations, and cost.

## Current milestone

**Version 1 — Foundation, HTTPS, and Entra admin SSO**

- Flask, SQLAlchemy, and Bootstrap storefront
- Product catalog, articles, contact messages, and admin dashboard
- `/healthz` endpoint for platform health checks
- Local SQLite for the first baseline
- Entra OpenID Connect sign-in for admin access
- Managed identity plus Key Vault for the Entra client secret
- Caddy HTTPS proxy on the VM
- Deployable to Azure VM and Azure App Service

## Architecture evolution

```text
Version 1

Browser
   |
   +-- HTTPS / Caddy on VM -----------------> Flask / Gunicorn -> SQLite
   |         or
   +-- Azure App Service -------------------> Flask / Gunicorn -> SQLite
                 |
                 +-- Entra ID login
                 +-- Managed Identity -> Key Vault
```

Current live targets:

- VM: `https://azure-app01-learn.centralindia.cloudapp.azure.com`
- App Service: `https://azure-architect-learning-app-2026-hnfjdxdxbmc6bjht.westus3-01.azurewebsites.net`

## Learning versions

| Version | Curriculum focus | Planned platform change | Status |
|---|---|---|---|
| v1 | Modules 1-4 | VM, App Service, HTTPS, Entra SSO, Key Vault | Foundation |
| v2 | Modules 5-6 | Blob Storage and Azure SQL | Planned |
| v3 | Modules 7-8 | Service Bus, Functions, API Management | Planned |
| v4 | Module 9 | Analytics and event telemetry | Planned |
| v5 | Modules 10-12 | Bicep, CI/CD, monitoring and alerts | Planned |
| v6 | Modules 13-15 | Security, governance and FinOps controls | Planned |
| v7 | Modules 16-18 | Zones, BCDR, autoscale and performance tests | Planned |
| v8 | Modules 19-21 | Landing zone, hybrid connectivity and migration | Planned |
| v9 | Modules 25-29 | AI, platform engineering, AKS and compliance | Planned |

See [docs/LEARNING_LOG.md](docs/LEARNING_LOG.md) and
[docs/architecture/v1.md](docs/architecture/v1.md).

## Run locally

Requirements: Python 3.11+, pip, and Git.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install pytest
cp .env.example .env
pytest -q
flask run
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

Open `http://localhost:5000`. Local mode keeps Entra SSO disabled so the public
site and local admin flow can be tested without Azure resources.

## Health and application routes

```text
/healthz             Public JSON health check
/                    Storefront
/products            Product catalog
/articles            Articles
/contact             Contact form
/admin/dashboard     Entra-protected admin area
/auth/login          Starts Entra authorization-code flow
/auth/callback       Entra callback
```

## Azure configuration

Set these application settings for an SSO-enabled deployment:

```text
SSO_ENABLED=true
ENTRA_TENANT_ID=<tenant-id>
ENTRA_CLIENT_ID=<application-client-id>
ENTRA_REDIRECT_URI=https://<host>/auth/callback
PUBLIC_BASE_URL=https://<host>
KEY_VAULT_NAME=<key-vault-name>
KEY_VAULT_SECRET_NAME=entra-client-secret
```

The compute identity needs `Key Vault Secrets User` on the vault. The client
secret is loaded from Key Vault when sign-in starts. Never commit a client
secret, connection string, or deployment credential. If `SECRET_KEY` is not
provided, Gunicorn preload generates one process-level session key; a later
production milestone can persist shared session state.

## Deployment

- [Azure deployment guide](DEPLOYMENT.md)
- VM startup: Gunicorn on localhost behind Caddy
- App Service startup: direct Gunicorn command
- Container build: `Dockerfile`

## Git learning workflow

Use real milestones rather than empty activity commits:

```bash
git switch -c module-05-storage
# implement and document the module
pytest -q
git add .
git commit -m "feat(module-05): move product images to Blob Storage"
git tag v2-module-05-storage
git push origin module-05-storage --tags
```

Every module change should update:

1. application code and tests,
2. the module entry in `docs/LEARNING_LOG.md`,
3. deployment/configuration documentation,
4. an architecture diagram or ADR when the design changes,
5. cost and cleanup notes.

## Security and current limitations

- SQLite is intentionally used only for the v1 baseline.
- A production version will replace SQLite with Azure SQL.
- Public images, messaging, caching, monitoring, autoscale, WAF, private
  endpoints, and BCDR are introduced only when their curriculum modules begin.
- The Entra client secret is retrieved from Key Vault through managed identity.
- Flask session cookies are signed by `SECRET_KEY` or a process-level random
  key generated for the current Gunicorn master.
- `/healthz` remains public; the admin area requires Entra authentication.

## Cost and cleanup

The current App Service plan is Free F1. The VM remains the primary cost-bearing
resource and should be deallocated when not used. SQLite files, disks, public
IP addresses, Key Vault, and App Service plans should be reviewed before
deleting a lab resource group.

## Source

This learning foundation was imported from
[corpsman03/carved-rock-website](https://github.com/corpsman03/carved-rock-website)
commit `f804bc6331a159fa750fa20e4a51edb981b6499e`. Azure learning changes are
tracked from this baseline in this folder. See [SOURCE.md](SOURCE.md).
