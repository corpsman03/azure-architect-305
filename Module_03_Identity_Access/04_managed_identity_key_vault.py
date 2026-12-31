"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  LESSON 04 — Managed Identity & Key Vault                                  ║
║  The zero-credential pattern every architect must know                     ║
╚══════════════════════════════════════════════════════════════════════════════╝

WHAT IS MANAGED IDENTITY? (Baby Explanation)
════════════════════════════════════════════

  Imagine you have a ROBOT EMPLOYEE.
  Instead of giving the robot a username and password (which it could lose),
  the BUILDING itself recognizes the robot.

  "Hey, I know you. You're Robot-42. You work here. Come in."

  No password to store. No password to rotate. No password to leak.

  That's Managed Identity:
  Azure resources get an identity AUTOMATICALLY managed by Azure.
  No credentials in code. No secrets in config files. Ever.

WHY THIS IS THE #1 SECURITY PATTERN:
═════════════════════════════════════

  ┌─────────────────────────────────────────────────────────────────┐
  │  WITHOUT Managed Identity:                                      │
  │    Code has connection string with password → GitHub leak →     │
  │    attacker gets into your database → data breach               │
  │                                                                 │
  │  WITH Managed Identity:                                         │
  │    Code has NO credentials → nothing to leak → no breach        │
  │                                                                 │
  │  "The most secure credential is the one that doesn't exist."   │
  └─────────────────────────────────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════
PART 1: TWO TYPES OF MANAGED IDENTITY
═══════════════════════════════════════════════════════════════════════

  ┌──────────────────────┬──────────────────────────────────────────┐
  │  SYSTEM-ASSIGNED     │  USER-ASSIGNED                           │
  ├──────────────────────┼──────────────────────────────────────────┤
  │  1:1 with resource   │  Independent resource                   │
  │  Created WITH the    │  Created separately, attached to        │
  │  resource            │  one or MORE resources                  │
  │  Deleted WITH the    │  Persists after resource deletion       │
  │  resource            │                                          │
  │  Can't be shared     │  CAN be shared across resources         │
  │  Lifecycle: automatic│  Lifecycle: you manage it               │
  └──────────────────────┴──────────────────────────────────────────┘

  WHEN TO USE WHICH:

  System-Assigned:
    ✅ Single resource needs access to something
    ✅ You want lifecycle tied to the resource
    ✅ Simple scenarios (1 App Service → 1 database)
    Example: VM that reads from Blob Storage

  User-Assigned:
    ✅ Multiple resources need the SAME identity
    ✅ Pre-authorize before resource creation
    ✅ Resources get recreated frequently (auto-scale)
    Example: 10 VMs in a scale set → all use same identity

  ARCHITECT DECISION TREE:
  ┌─────────────────────────────────────────┐
  │  Need identity for ONE resource?        │
  │    YES → System-Assigned                │
  │    NO ─→ Need to SHARE across many?     │
  │           YES → User-Assigned           │
  │           NO ─→ Scale set / VMSS?       │
  │                  YES → User-Assigned    │
  │                  NO  → System-Assigned  │
  └─────────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════
PART 2: HOW MANAGED IDENTITY WORKS UNDER THE HOOD
═══════════════════════════════════════════════════════════════════════

  TOKEN ACQUISITION FLOW:
  ┌──────────────┐   1. "Give me a token   ┌──────────────┐
  │  YOUR APP    │      for Key Vault"      │  IMDS        │
  │  (on VM/App) │ ───────────────────────→ │  (metadata   │
  │              │                           │   endpoint)  │
  │              │                           │ 169.254.169. │
  │              │                           │ 254          │
  │              │ ←─────────────────────── │              │
  └──────────────┘   2. Access Token        └──────────────┘
       │                                          │
       │  3. Use token to call                    │ Talks to
       │     Key Vault                            │ Entra ID
       ▼                                          ▼
  ┌──────────────┐                          ┌──────────────┐
  │  KEY VAULT   │                          │  ENTRA ID    │
  │              │                          │  (issues JWT) │
  └──────────────┘                          └──────────────┘

  IMDS = Instance Metadata Service (local to the VM)
  URL: http://169.254.169.254/metadata/identity/oauth2/token
  Only accessible FROM the resource itself (not from internet)

  FOR APP SERVICE / FUNCTIONS:
  Environment variables are set automatically:
    IDENTITY_ENDPOINT = https://your-app.scm.azurewebsites.net/...
    IDENTITY_HEADER = secret header value

═══════════════════════════════════════════════════════════════════════
PART 3: KEY VAULT — THE SECRETS VAULT
═══════════════════════════════════════════════════════════════════════

  WHAT IS KEY VAULT?
  A centralized, secure store for:
    • Secrets (connection strings, API keys, passwords)
    • Keys (encryption keys for data protection)
    • Certificates (TLS/SSL certificates)

  KEY VAULT ARCHITECTURE:
  ┌──────────────────────────────────────────────────────┐
  │  KEY VAULT (kv-myapp-prod-eus)                       │
  │  ┌────────────────────────────────────────────────┐  │
  │  │  SECRETS                                        │  │
  │  │  ├── db-connection-string                       │  │
  │  │  ├── api-key-stripe                             │  │
  │  │  └── storage-account-key                        │  │
  │  ├────────────────────────────────────────────────┤  │
  │  │  KEYS                                           │  │
  │  │  ├── data-encryption-key (RSA-2048)             │  │
  │  │  └── signing-key (EC P-256)                     │  │
  │  ├────────────────────────────────────────────────┤  │
  │  │  CERTIFICATES                                   │  │
  │  │  ├── wildcard-myapp-com                         │  │
  │  │  └── api-mtls-cert                              │  │
  │  └────────────────────────────────────────────────┘  │
  │                                                      │
  │  ACCESS: RBAC (recommended) or Access Policies       │
  │  NETWORK: Private Endpoint + Firewall rules          │
  │  SKU: Standard ($0.03/10K ops) or Premium (HSM)      │
  │  SOFT DELETE: Enabled by default (7-90 days)         │
  │  PURGE PROTECTION: Enable for production!            │
  └──────────────────────────────────────────────────────┘

  KEY VAULT RBAC ROLES (Data Plane):
  ┌──────────────────────────────────┬──────────────────────┐
  │  ROLE                            │  ACCESS               │
  ├──────────────────────────────────┼──────────────────────┤
  │  Key Vault Administrator         │  Full CRUD on all     │
  │  Key Vault Secrets Officer       │  CRUD on secrets      │
  │  Key Vault Secrets User          │  READ secrets         │
  │  Key Vault Crypto Officer        │  CRUD on keys         │
  │  Key Vault Crypto User           │  Use keys (encrypt)   │
  │  Key Vault Certificates Officer  │  CRUD on certs        │
  │  Key Vault Reader                │  Read metadata only   │
  └──────────────────────────────────┴──────────────────────┘

═══════════════════════════════════════════════════════════════════════
PART 4: THE GOLDEN PATTERN — MI + KEY VAULT
═══════════════════════════════════════════════════════════════════════

  THE ZERO-CREDENTIAL PATTERN:

  ┌──────────────┐  Managed Identity  ┌──────────────┐
  │  APP SERVICE │ ──────────────────→ │  KEY VAULT   │
  │  (with MI)   │  "I need secret    │  (secrets)   │
  │              │   db-conn-string"  │              │
  │              │ ←────────────────── │              │
  │              │  Here's the value  │              │
  └──────────────┘                     └──────────────┘
       │
       │ Uses secret to connect
       ▼
  ┌──────────────┐
  │  SQL DATABASE│
  └──────────────┘

  STEP BY STEP CLI:
  ──────────────────

  # Variables
  RG="rg-identity-demo"
  LOCATION="eastus"
  KV_NAME="kv-demo-$(openssl rand -hex 4)"
  APP_NAME="app-demo-mi"
  PLAN_NAME="plan-demo"

  # 1. Create Resource Group
  az group create --name $RG --location $LOCATION

  # 2. Create Key Vault with RBAC authorization
  az keyvault create \
    --name $KV_NAME \
    --resource-group $RG \
    --location $LOCATION \
    --enable-rbac-authorization true \
    --enable-purge-protection true

  # 3. Store a secret (you need Key Vault Secrets Officer role)
  MY_OBJECT_ID=$(az ad signed-in-user show --query id -o tsv)
  KV_ID=$(az keyvault show --name $KV_NAME --query id -o tsv)

  az role assignment create \
    --assignee $MY_OBJECT_ID \
    --role "Key Vault Secrets Officer" \
    --scope $KV_ID

  az keyvault secret set \
    --vault-name $KV_NAME \
    --name "db-connection-string" \
    --value "Server=tcp:myserver.database.windows.net;Database=mydb;"

  # 4. Create App Service with System-Assigned Managed Identity
  az appservice plan create --name $PLAN_NAME --resource-group $RG --sku B1
  az webapp create --name $APP_NAME --resource-group $RG --plan $PLAN_NAME
  az webapp identity assign --name $APP_NAME --resource-group $RG

  # 5. Get the MI's principal ID
  MI_PRINCIPAL_ID=$(az webapp identity show --name $APP_NAME --resource-group $RG --query principalId -o tsv)

  # 6. Grant MI access to read Key Vault secrets
  az role assignment create \
    --assignee $MI_PRINCIPAL_ID \
    --role "Key Vault Secrets User" \
    --scope $KV_ID

  # 7. Configure App Service to use Key Vault reference
  # In App Settings, use: @Microsoft.KeyVault(VaultName=kv-demo-xxx;SecretName=db-connection-string)
  az webapp config appsettings set \
    --name $APP_NAME \
    --resource-group $RG \
    --settings "DB_CONN=@Microsoft.KeyVault(VaultName=$KV_NAME;SecretName=db-connection-string)"

  # Now App Service reads the secret automatically via MI!
  # No credentials in code or config. Zero secrets exposed.

═══════════════════════════════════════════════════════════════════════
PART 5: USER-ASSIGNED MANAGED IDENTITY
═══════════════════════════════════════════════════════════════════════

  # ─── Create a user-assigned managed identity ───────────────────
  az identity create \
    --name "mi-shared-app" \
    --resource-group $RG \
    --location $LOCATION

  # ─── Get its details ────────────────────────────────────────────
  MI_ID=$(az identity show --name "mi-shared-app" --resource-group $RG --query id -o tsv)
  MI_PRINCIPAL=$(az identity show --name "mi-shared-app" --resource-group $RG --query principalId -o tsv)
  MI_CLIENT=$(az identity show --name "mi-shared-app" --resource-group $RG --query clientId -o tsv)

  # ─── Assign to App Service ─────────────────────────────────────
  az webapp identity assign \
    --name $APP_NAME \
    --resource-group $RG \
    --identities $MI_ID

  # ─── Assign to a VM ────────────────────────────────────────────
  az vm identity assign \
    --name "my-vm" \
    --resource-group $RG \
    --identities $MI_ID

  # ─── Grant RBAC to the user-assigned MI ─────────────────────────
  az role assignment create \
    --assignee $MI_PRINCIPAL \
    --role "Storage Blob Data Reader" \
    --scope "/subscriptions/<sub-id>/resourceGroups/$RG"

═══════════════════════════════════════════════════════════════════════
PART 6: MANAGED IDENTITY SUPPORT ACROSS SERVICES
═══════════════════════════════════════════════════════════════════════

  ┌───────────────────────────────┬──────────┬──────────────┐
  │  SERVICE                      │  SYSTEM  │  USER-ASSIGN │
  ├───────────────────────────────┼──────────┼──────────────┤
  │  Virtual Machines             │  ✅      │  ✅           │
  │  VM Scale Sets                │  ✅      │  ✅           │
  │  App Service / Functions      │  ✅      │  ✅           │
  │  Container Apps               │  ✅      │  ✅           │
  │  AKS (Kubelet, Control Plane) │  ✅      │  ✅           │
  │  Logic Apps                   │  ✅      │  ✅           │
  │  Data Factory                 │  ✅      │  ✅           │
  │  API Management               │  ✅      │  ✅           │
  │  Azure SQL (outbound)         │  ✅      │  ✅           │
  │  Synapse Analytics            │  ✅      │  ✅           │
  │  Azure DevOps (service conn)  │  ──      │  ✅           │
  │  GitHub Actions (federated)   │  ──      │  ✅           │
  └───────────────────────────────┴──────────┴──────────────┘

═══════════════════════════════════════════════════════════════════════
PART 7: COMMON MISTAKES
═══════════════════════════════════════════════════════════════════════

  MISTAKE 1: Storing secrets in app settings / env vars
  ─────────────────────────────────────────────────────
  WRONG: az webapp config appsettings set --settings "DB_PASS=MyP@ss!"
  RIGHT: Use Key Vault reference: @Microsoft.KeyVault(VaultName=...;SecretName=...)
         App reads from Key Vault via MI. No plain-text secrets.

  MISTAKE 2: Using Access Policies instead of RBAC for Key Vault
  ──────────────────────────────────────────────────────────────
  WRONG: Access Policies (legacy, hard to audit, per-vault config)
  RIGHT: RBAC authorization (consistent with rest of Azure, auditable)
         --enable-rbac-authorization true

  MISTAKE 3: Forgetting Key Vault firewall / Private Endpoint
  ──────────────────────────────────────────────────────────
  WRONG: Key Vault with public access from all networks
  RIGHT: Private Endpoint for production Key Vaults
         + "Allow trusted Microsoft services" for MI access

═══════════════════════════════════════════════════════════════════════
PRACTICE EXERCISES
═══════════════════════════════════════════════════════════════════════

  EASY:
    → Create a Key Vault and store a secret using CLI
    → Read the secret back with: az keyvault secret show

  MEDIUM:
    → Create an App Service with system-assigned MI
    → Grant MI "Key Vault Secrets User" on your Key Vault
    → Add a Key Vault reference in app settings

  HARD:
    → Create a user-assigned MI shared by an App Service and a VM
    → Grant the MI access to Storage (Blob Data Reader) and
      Key Vault (Secrets User)
    → Verify both resources can read blobs and secrets

═══════════════════════════════════════════════════════════════════════
QUICK QUIZ (5 Questions)
═══════════════════════════════════════════════════════════════════════

  Q1: What is the main benefit of Managed Identity?
      a) Faster authentication
      b) No credentials to manage ✓
      c) More roles available
      d) Cheaper than service principals

  Q2: System-assigned MI is deleted when...?
      a) You manually delete it
      b) The resource it's attached to is deleted ✓
      c) The subscription expires
      d) After 90 days of inactivity

  Q3: Which Key Vault role lets an app READ secrets?
      a) Key Vault Administrator
      b) Key Vault Secrets Officer
      c) Key Vault Secrets User ✓
      d) Key Vault Reader

  Q4: What is the recommended authorization model for Key Vault?
      a) Access Policies
      b) RBAC ✓
      c) Shared Access Signatures
      d) Connection strings

  Q5: How does a VM get a token using Managed Identity?
      a) Calls Entra ID directly
      b) Uses a stored password
      c) Calls IMDS at 169.254.169.254 ✓
      d) Uses a certificate

═══════════════════════════════════════════════════════════════════════
INTERVIEW QUESTION
═══════════════════════════════════════════════════════════════════════

  Q: "How would you eliminate all secrets from your application code?"

  STRONG ANSWER:
  "I implement the zero-credential pattern using Managed Identity
   and Key Vault:

   1. ENABLE MI: Every Azure resource (App Service, VM, AKS, Functions)
      gets a system-assigned or user-assigned managed identity.

   2. KEY VAULT: All secrets, connection strings, API keys, and
      certificates are stored in Key Vault with RBAC authorization.

   3. RBAC GRANT: Each MI gets 'Key Vault Secrets User' role on
      the specific Key Vault it needs.

   4. APP CONFIG: Use Key Vault references in App Settings:
      @Microsoft.KeyVault(VaultName=...;SecretName=...)
      Or use Azure SDK's DefaultAzureCredential in code.

   5. DATABASE: For Azure SQL, use Entra authentication with MI
      instead of SQL auth (no connection string password).

   6. STORAGE: Use MI + RBAC (Storage Blob Data Contributor)
      instead of storage account keys.

   7. NETWORK: Key Vaults behind Private Endpoints, restricting
      access to only the VNet where the app runs.

   Result: Zero credentials in code, zero secrets in config files,
   zero passwords to rotate. Key Vault handles rotation, MI handles
   authentication, RBAC handles authorization."

═══════════════════════════════════════════════════════════════════════
  NEXT → 05_pim_jit_access.py (PIM & Just-In-Time Access)
═══════════════════════════════════════════════════════════════════════
"""

print("LESSON 04: Managed Identity & Key Vault")
print("=" * 50)
print()
print("  Key Takeaways:")
print("  1. Managed Identity = no credentials to manage")
print("  2. System-assigned = 1:1, User-assigned = shared")
print("  3. Key Vault + RBAC (not Access Policies)")
print("  4. Zero-credential pattern: MI → Key Vault → Target")
print("  5. NEVER store secrets in code or app settings plain text")
print()
print("  NEXT → 05_pim_jit_access.py")
