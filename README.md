# Azure Architect 305 Learning Repository

A focused, versioned Azure architecture portfolio for Manish's AZ-305 learning
journey. This repository intentionally contains only the work completed so far:

- Module 3: Identity Access — lessons `00`, `01`, `03`, and `04`
- the Carved Rock Azure learning application
- the complete Module 3 hands-on SSO lab and architecture record

New modules are added only when they are completed, so Git history remains a
clear record of architectural progress.

## Current milestone

**v1 — Identity, VM/App Service hosting, HTTPS, and secure admin access**

The same Flask application is deployed to an IaaS VM and PaaS App Service. Both
use Microsoft Entra authorization-code flow for admin access and retrieve the
client secret through managed identity and Key Vault.

```text
Browser
   |
   +-- HTTPS / Caddy --------> Azure VM -> Gunicorn -> Flask -> SQLite
   |                                  |
   +-- HTTPS ----------------> App Service -> Gunicorn -> Flask -> SQLite
                                      |
                                  Entra ID login
                                      |
                         Managed Identity -> Key Vault
```

## Repository contents

```text
Module_03_Identity_Access/
├── 00_module_overview.py
├── 01_entra_id_fundamentals.py
├── 03_rbac_least_privilege.py
├── 04_managed_identity_key_vault.py
└── 05_module_lab_carved_rock_sso.py

carved-rock/
├── app.py
├── models.py
├── templates/
├── static/
├── tests
└── Azure deployment files

docs/
└── labs/module-03-carved-rock-sso.md

infra/
└── recovery/
    ├── current-state.json
    ├── capture-state.ps1
    ├── rebuild.ps1
    └── teardown.ps1
```

## What this milestone teaches

| Topic | Azure concept | Evidence |
|---|---|---|
| Entra fundamentals | Tenant, application, service principal, OIDC | [Lesson 01](Module_03_Identity_Access/01_entra_id_fundamentals.py) |
| Least privilege | Azure RBAC and role assignment scope | [Lesson 03](Module_03_Identity_Access/03_rbac_least_privilege.py) |
| Secretless access | System-assigned managed identity and Key Vault | [Lesson 04](Module_03_Identity_Access/04_managed_identity_key_vault.py) |
| Hands-on integration | VM + App Service + Caddy + Entra + Key Vault | [Lab guide](docs/labs/module-03-carved-rock-sso.md) |

## Run the application locally

```bash
cd carved-rock
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install pytest
cp .env.example .env
pytest -q
flask run
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

Local mode deliberately keeps SSO disabled. Azure-mode values are documented in
`carved-rock/.env.example` and the lab guide.

The non-secret live deployment inventory and confirmation-gated teardown/rebuild
process are documented in [infra/recovery/README.md](infra/recovery/README.md).
No recovery script deletes resources unless explicitly invoked.

## Live v1 endpoints

- VM: https://azure-app01-learn.centralindia.cloudapp.azure.com/
- VM health: https://azure-app01-learn.centralindia.cloudapp.azure.com/healthz
- App Service: https://azure-architect-learning-app-2026-hnfjdxdxbmc6bjht.westus3-01.azurewebsites.net/
- App Service health: https://azure-architect-learning-app-2026-hnfjdxdxbmc6bjht.westus3-01.azurewebsites.net/healthz

The admin route is `/admin/dashboard`; it redirects to Microsoft Entra.

## Git workflow

Use meaningful module milestones:

```bash
git switch -c module-03-carved-rock-sso
# implement, test, and document
pytest -q
git add .
git commit -m "feat(module-03): add Entra SSO to Carved Rock"
git tag v1-module-03-identity
git push -u origin module-03-carved-rock-sso
git push origin v1-module-03-identity
```

Never commit `.env`, client secrets, PFX files, access tokens, or Key Vault
values.

## Cost and cleanup

The learning deployment intentionally uses:

- App Service Free F1
- one VM, deallocated when not used
- Standard Key Vault with a small number of secret operations
- no Application Insights or Defender plan for this baseline

Review the resource group before deleting lab resources.

## Scope rule

This repository grows by completed Azure module, not by copying the full
29-module workspace at once. The next module is added only after it has been
implemented, tested, deployed, documented, and tagged.
