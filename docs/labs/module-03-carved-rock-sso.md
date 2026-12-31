# Module 3 Hands-On Lab: Entra SSO for Carved Rock

## Baby explanation

Entra ID is the security desk outside the application. The storefront is public,
but the admin dashboard requires a visitor to show a temporary pass issued by
the tenant. The VM or App Service never stores the Entra password.

## Objective

Deploy one application to:

- an Azure Linux VM through Caddy and Gunicorn,
- an Azure App Service Linux plan,
- Microsoft Entra authorization-code flow with PKCE,
- Azure Key Vault through system-assigned managed identity.

## Success criteria

- Both hosts serve `/healthz`.
- Both hosts serve the Carved Rock storefront.
- `/admin/dashboard` redirects to `/auth/login`.
- `/auth/login` redirects to the correct tenant and client ID.
- The consent page names the current app registration.
- After consent and sign-in, the dashboard displays the signed-in user.
- VM inbound access remains restricted to the learner's public IP.
- No secret value appears in Git, source code, or system settings.

## Architecture

```text
User
  |
  +---- https://vm-dns/... ----------------------+
  |                                              |
  |                                       Caddy :443
  |                                              |
  |                                      Gunicorn 127.0.0.1
  |                                              |
  +---- https://app.azurewebsites.net ----------+
                                                 |
                                           Flask + SQLite v1
                                                 |
                                     Entra ID authorization code
                                                 |
                                      VM/App Service managed identity
                                                 |
                                             Key Vault
                                      entra-client-secret
```

## Variables

Use PowerShell in Azure Cloud Shell:

```powershell
$RG = "AZURE-ARCHITECT"
$VM_NAME = "azure-app01"
$WEBAPP_RG = "azure-architect-learning-app-2026_group"
$WEBAPP_NAME = "azure-architect-learning-app-2026"
$KV_NAME = "kv-<unique-name>"
$APP_NAME = "carved-rock-azure-learning-v1"
```

Derive the VM DNS name instead of hard-coding it:

```powershell
$nicId = az vm show -g $RG -n $VM_NAME --query "networkProfile.networkInterfaces[0].id" -o tsv
$pipId = az network nic show --ids $nicId --query "ipConfigurations[0].publicIPAddress.id" -o tsv
$vmFqdn = az network public-ip show --ids $pipId --query dnsSettings.fqdn -o tsv
$webFqdn = az webapp show -g $WEBAPP_RG -n $WEBAPP_NAME --query defaultHostName -o tsv
$vmCallback = "https://$vmFqdn/auth/callback"
$webCallback = "https://$webFqdn/auth/callback"
```

## Part 1: Host the baseline application

1. Use `carved-rock/` from this repository.
2. Install requirements and run the tests:

   ```bash
   cd carved-rock
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   pip install pytest
   pytest -q
   ```

3. Confirm local endpoints:

   ```bash
   flask run
   curl http://127.0.0.1:5000/healthz
   ```

4. Deploy the same ZIP/package to the VM and App Service. Keep one startup
   command and one health endpoint on both targets.

## Part 2: Give the VM a stable HTTPS endpoint

1. Add a DNS name label to the VM public IP.
2. Install Caddy on the VM.
3. Configure Caddy:

   ```caddyfile
   your-vm-fqdn.example {
     reverse_proxy 127.0.0.1:8000
   }
   ```

4. Run Gunicorn bound to localhost:

   ```bash
   gunicorn --bind 127.0.0.1:8000 --workers 1 --preload --timeout 120 app:app
   ```

5. Temporarily allow TCP 80 and 443 from the Internet for certificate
   issuance. After the certificate is issued, restore inbound 443 to the
   learner's IP and remove public port 80. Certificate renewal requires a
   planned temporary opening or a DNS-based certificate method.

## Part 3: Create the tenant-local Entra application

```powershell
$app = az ad app create `
  --display-name $APP_NAME `
  --sign-in-audience AzureADMyOrg `
  --web-redirect-uris $vmCallback $webCallback `
  -o json | ConvertFrom-Json

$clientId = $app.appId
$clientId
```

Create the client secret and keep its value in a variable:

```powershell
$clientSecret = az ad app credential reset `
  --id $app.id `
  --display-name "carved-rock-v1-secret" `
  --years 1 `
  --query password -o tsv
```

Do not print `$clientSecret`, paste it into chat, or commit it.

## Part 4: Store the secret in Key Vault

```powershell
az keyvault secret set `
  --vault-name $KV_NAME `
  --name entra-client-secret `
  --value $clientSecret `
  -o none

$clientSecret = $null
```

## Part 5: Enable system-assigned managed identities

```powershell
$vmMi = az vm identity assign `
  -g $RG `
  -n $VM_NAME `
  --query principalId -o tsv

$webMi = az webapp identity assign `
  -g $WEBAPP_RG `
  -n $WEBAPP_NAME `
  --query principalId -o tsv

$kvId = az keyvault show -n $KV_NAME --query id -o tsv
```

Grant read-only secret access:

```powershell
az role assignment create `
  --assignee-object-id $vmMi `
  --assignee-principal-type ServicePrincipal `
  --role "Key Vault Secrets User" `
  --scope $kvId

az role assignment create `
  --assignee-object-id $webMi `
  --assignee-principal-type ServicePrincipal `
  --role "Key Vault Secrets User" `
  --scope $kvId
```

Wait for RBAC propagation.

## Part 6: Configure both applications

Use the same values on both hosts, changing only the redirect/base URL:

```text
SSO_ENABLED=true
ENTRA_TENANT_ID=<tenant-id>
ENTRA_CLIENT_ID=<new-client-id>
ENTRA_REDIRECT_URI=https://<host>/auth/callback
PUBLIC_BASE_URL=https://<host>
KEY_VAULT_NAME=<key-vault-name>
KEY_VAULT_SECRET_NAME=entra-client-secret
```

For App Service:

```powershell
az webapp config appsettings set `
  -g $WEBAPP_RG `
  -n $WEBAPP_NAME `
  --settings `
    SSO_ENABLED=true `
    ENTRA_TENANT_ID="<tenant-id>" `
    ENTRA_CLIENT_ID="$clientId" `
    ENTRA_REDIRECT_URI="$webCallback" `
    PUBLIC_BASE_URL="https://$webFqdn" `
    KEY_VAULT_NAME="$KV_NAME" `
    KEY_VAULT_SECRET_NAME="entra-client-secret" `
    WEBSITES_PORT=8000 `
    WEB_CONCURRENCY=1 `
    -o none
```

## Part 7: Deploy and validate

Health:

```powershell
Invoke-RestMethod "https://$vmFqdn/healthz"
Invoke-RestMethod "https://$webFqdn/healthz"
```

Expected:

```json
{"app":"carved-rock-fitness","status":"ok","version":"v1"}
```

Open:

```text
https://<host>/admin/dashboard
```

Expected flow:

```text
/admin/dashboard
  -> /auth/login
  -> login.microsoftonline.com
  -> /auth/callback
  -> /admin/dashboard
```

The first interactive sign-in shows a permissions page. Review the app name
and click Accept. Subsequent visits can reuse the Entra session.

## Common errors

### AADSTS700016

**Plain English:** Entra cannot find the client application ID in the selected
tenant.

Fix:

1. Create the app registration in the same tenant.
2. Read its Application (client) ID.
3. Update `ENTRA_CLIENT_ID` on the VM and App Service.
4. Restart both compute targets.

### Login page keeps asking which account to use

Remove `prompt=select_account` from the MSAL request. The final v1 code omits an
explicit prompt so Entra can reuse an existing session.

### 500 on `/auth/login`

Check:

- Managed identity is enabled.
- `Key Vault Secrets User` is assigned.
- RBAC has propagated.
- `KEY_VAULT_NAME` and secret name are correct.
- the VM/App Service logs do not contain a Key Vault authorization error.

### 502 between Caddy and Gunicorn

Check Gunicorn, not Entra:

```bash
systemctl status carved-rock.service
curl http://127.0.0.1:8000/healthz
journalctl -u carved-rock.service -n 50 --no-pager
```

## Well-Architected review

| Pillar | Current v1 choice | Next improvement |
|---|---|---|
| Security | Entra SSO, managed identity, Key Vault, restricted VM ingress | Conditional Access, private endpoints, WAF |
| Reliability | Two separately hosted copies | Availability tests, zones, backup/restore |
| Cost | App Service F1 and deallocated VM | Budgets, alerts, right-sizing |
| Operations | `/healthz`, Gunicorn logs, systemd | Application Insights, alerts, IaC |
| Performance | Minimal Flask app | Caching, CDN, database connection tuning |

## Cleanup

```powershell
az group delete -g <lab-resource-group> --yes --no-wait
az ad app delete --id <app-object-id>
```

Delete only resources created for this module. Keep the Git commit, tag, and
documentation as portfolio evidence.
