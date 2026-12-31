# Azure recovery package

This directory captures the Module 3 Carved Rock deployment so the learning
environment can be deleted to control spend and rebuilt later.

## What can be restored

- Central India Linux VM with the current `Standard_D2as_v5` size
- 128 GiB Standard SSD LRS OS disk
- VNet, subnet, NIC, NSG, Standard static public IP, and DNS label
- Caddy HTTPS reverse proxy and Gunicorn systemd service
- West US 3 Free F1 App Service and Python startup command
- Key Vault plus newly generated client/session secrets
- System-assigned managed identity on both hosts
- `Key Vault Secrets User` role assignments
- Entra app registration, redirect URIs, and service principal
- The Carved Rock v1 application from the Git tag

The result is functionally equivalent to the current deployment. It is not a
byte-for-byte clone: resource IDs, managed-identity IDs, SSH host key, TLS
certificate, IP address, and secret values will be new.

## Before every teardown

1. Commit and push all application and recovery changes.
2. Confirm the Git tag is available remotely.
3. Run the live-state capture:

   ```powershell
   ./infra/recovery/capture-state.ps1
   ```

4. Review the generated JSON for accidental values. The script intentionally
   excludes values from settings whose names contain secret, password, key, or
   connection.
5. Preserve database data if the sample data has been changed. The current v1
   app uses a separate local SQLite database on the VM and App Service. A clean
   rebuild restores seeded sample data, not later user-created rows.

## Rebuild

Run from an Azure Cloud Shell PowerShell session with this repository checked
out:

```powershell
cd azure-architect-305
./infra/recovery/rebuild.ps1 -LearnerPublicIp "<your-current-public-ip>"
```

The script:

1. creates the two resource groups;
2. recovers the soft-deleted Key Vault or creates it;
3. recreates networking without the obsolete port-3000 rule;
4. creates the low-cost VM and Free F1 Web App;
5. enables managed identities and grants vault access;
6. reuses or recreates the Entra app registration;
7. rotates the Entra client secret and session secret into Key Vault;
8. deploys the same Git tag to both hosts;
9. obtains the Caddy certificate, then removes the temporary public port-80 rule.

Afterward, validate:

```powershell
Invoke-RestMethod https://azure-app01-learn.centralindia.cloudapp.azure.com/healthz
Invoke-RestMethod https://azure-architect-learning-app-2026-hnfjdxdxbmc6bjht.westus3-01.azurewebsites.net/healthz
```

Opening either `/admin/dashboard` may show the Entra consent page once. Review
the application name before selecting Accept.

## Teardown

Nothing in this repository deletes Azure resources automatically. The teardown
script requires the exact confirmation string:

```powershell
./infra/recovery/teardown.ps1 -Confirmation "DELETE ALL"
```

Add switches only when intentionally removing the matching objects:

```powershell
./infra/recovery/teardown.ps1 `
  -Confirmation "DELETE ALL" `
  -DeleteNetworkWatcherResourceGroup `
  -DeleteEntraApplication
```

Recommended cost-saving teardown:

- delete the VM and Web App resource groups;
- keep the Entra app registration because it costs nothing and preserves consent;
- do not purge the soft-deleted Key Vault unless permanent removal is required.

Deleting Network Watcher removes an unnecessary resource but normally does not
materially change cost. Azure may recreate a regional Network Watcher later when
a network diagnostic feature is used.

## Estimated stopped and deleted states

| State | Expected fixed cost |
|---|---:|
| VM deallocated; disk and public IP retained | About ₹1,320/month |
| VM resource group deleted; Web App remains F1 | About ₹0/month |
| Both resource groups deleted | About ₹0/month, excluding retained usage charges and taxes |

The zero-cost estimate assumes no other paid diagnostic, egress, certificate,
database, storage, or monitoring resources are created.
