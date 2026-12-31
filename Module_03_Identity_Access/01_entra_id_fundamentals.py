"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  LESSON 01 — Microsoft Entra ID Fundamentals                               ║
║  The identity backbone of every Azure environment                          ║
╚══════════════════════════════════════════════════════════════════════════════╝

WHAT IS MICROSOFT ENTRA ID? (Explain Like I'm 5)
═════════════════════════════════════════════════

  Think of Entra ID as the BOUNCER + GUEST LIST at a nightclub.

  WITHOUT Entra ID:
    - Everyone walks in   → no ID checked  → chaos
    - No one knows who's in the building  → security nightmare

  WITH Entra ID:
    - You show your ID (username)
    - Bouncer verifies it (password + MFA)
    - You get a wristband (token) that says what areas you can access
    - If your wristband expires, you need to re-verify

  OLD NAME: Azure Active Directory (Azure AD)
  NEW NAME: Microsoft Entra ID (renamed July 2023)

  It is NOT the same as on-premises Active Directory (AD DS).
  Entra ID = cloud-native identity provider.

WHY DOES THIS MATTER?
═════════════════════

  ┌─────────────────────────────────────────────────────────────────┐
  │  "Identity is the new security perimeter."                      │
  │                                                                 │
  │  In the cloud, there's no physical firewall.                    │
  │  The only thing standing between an attacker and your data      │
  │  is IDENTITY. If I steal your credentials, I AM you.            │
  └─────────────────────────────────────────────────────────────────┘

  Every Azure resource, every API call, every deployment
  goes through Entra ID for authentication first.

═══════════════════════════════════════════════════════════════════════
PART 1: CORE CONCEPTS — TENANT, DIRECTORY, IDENTITIES
═══════════════════════════════════════════════════════════════════════

TENANT = YOUR ORGANIZATION'S IDENTITY BOUNDARY
  ┌───────────────────────────────────────────────────────────────┐
  │  TENANT (e.g., wolterskluwer.onmicrosoft.com)                │
  │  ┌─────────────────────────────────────────────────────────┐  │
  │  │  USERS          GROUPS         APPLICATIONS             │  │
  │  │  manish@wk.com  Engineering    Azure Portal             │  │
  │  │  sarah@wk.com   SRE-Team       GitHub Enterprise        │  │
  │  │  bob@wk.com     Architects     Custom App               │  │
  │  │  guest@ext.com  ── B2B Guest   Power BI                 │  │
  │  └─────────────────────────────────────────────────────────┘  │
  │  ┌─────────────────────────────────────────────────────────┐  │
  │  │  SERVICE PRINCIPALS    MANAGED IDENTITIES               │  │
  │  │  CI/CD Pipeline        VM System Identity               │  │
  │  │  Terraform SP          App Service Identity             │  │
  │  └─────────────────────────────────────────────────────────┘  │
  │  ┌─────────────────────────────────────────────────────────┐  │
  │  │  DEVICES    CONDITIONAL ACCESS    ENTERPRISE APPS       │  │
  │  └─────────────────────────────────────────────────────────┘  │
  └───────────────────────────────────────────────────────────────┘

  KEY FACTS:
  • 1 Tenant = 1 Directory = 1 Organization
  • Tenant ID = a GUID (e.g., 72f988bf-86f1-41af-91ab-2d7cd011db47)
  • Custom domain: wolterskluwer.com (verified via DNS TXT record)
  • Default domain: wolterskluwer.onmicrosoft.com
  • A tenant can have MANY subscriptions, but a subscription has ONE tenant

═══════════════════════════════════════════════════════════════════════
PART 2: IDENTITY TYPES
═══════════════════════════════════════════════════════════════════════

  ┌───────────────────────────────────────────────────────────────────┐
  │  IDENTITY TYPE     │  WHAT            │  EXAMPLE                  │
  ├────────────────────┼──────────────────┼───────────────────────────┤
  │  User              │  Human person    │  manish@company.com       │
  │  Guest User (B2B)  │  External person │  vendor@partner.com       │
  │  Group             │  Collection      │  SRE-Team, All Engineers  │
  │  Service Principal │  App identity    │  Terraform, CI/CD         │
  │  Managed Identity  │  Azure resource  │  VM, App Service, AKS     │
  │  Device            │  Machine/laptop  │  Manish's laptop          │
  │  Workload Identity │  K8s pod, GitHub │  Federated credential     │
  └───────────────────────────────────────────────────────────────────┘

  USERS — The humans
  ──────────────────
  • Member users: Created in your tenant (full access to directory)
  • Guest users (B2B): Invited from another tenant (limited by default)
  • B2C users: Consumer identities (social login: Google, Facebook)

  GROUPS — Collections of identities
  ────────────────────────────────────
  • Security groups: For RBAC, resource access
  • Microsoft 365 groups: For collaboration (Teams, SharePoint)
  • Assigned membership: Manual add/remove
  • Dynamic membership: Auto-populated based on rules
    Example rule: user.department -eq "Engineering"

  SERVICE PRINCIPALS — App identities
  ─────────────────────────────────────
  When you register an app in Entra ID:
    App Registration → creates → Application object (template)
                     → creates → Service Principal (instance in tenant)

  Think of it like:
    Application = Cookie cutter (definition)
    Service Principal = Cookie (actual identity in your tenant)

═══════════════════════════════════════════════════════════════════════
PART 3: ENTRA ID EDITIONS
═══════════════════════════════════════════════════════════════════════

  ┌─────────────┬───────────────────────────────────────────────┐
  │  EDITION    │  KEY FEATURES                                 │
  ├─────────────┼───────────────────────────────────────────────┤
  │  Free       │  Basic user/group management, SSO (10 apps)  │
  │             │  Self-service password change                 │
  ├─────────────┼───────────────────────────────────────────────┤
  │  P1         │  Conditional Access, Dynamic groups           │
  │  ($6/user)  │  Self-service password reset (SSPR)           │
  │             │  Hybrid identity (on-prem sync)               │
  │             │  App Proxy for on-prem apps                   │
  ├─────────────┼───────────────────────────────────────────────┤
  │  P2         │  Everything in P1 +                           │
  │  ($9/user)  │  PIM (Privileged Identity Management)         │
  │             │  Identity Protection (risk-based CA)          │
  │             │  Access Reviews                               │
  │             │  Entitlement Management                       │
  ├─────────────┼───────────────────────────────────────────────┤
  │  Governance │  Everything in P2 +                           │
  │  ($7 addon) │  Lifecycle Workflows                          │
  │             │  Machine Learning access certifications       │
  └─────────────┴───────────────────────────────────────────────┘

  ARCHITECT DECISION:
    For enterprise: Always P2 (PIM + Identity Protection are must-haves)
    For startups: P1 minimum (Conditional Access is critical)
    Free tier: Only for dev/test tenants

═══════════════════════════════════════════════════════════════════════
PART 4: ENTRA ID vs ON-PREMISES AD DS
═══════════════════════════════════════════════════════════════════════

  This is one of the most common interview confusions!

  ┌────────────────────┬───────────────────┬────────────────────┐
  │  FEATURE           │  AD DS (On-Prem)  │  Entra ID (Cloud)  │
  ├────────────────────┼───────────────────┼────────────────────┤
  │  Protocol          │  Kerberos, LDAP   │  OAuth 2.0, OIDC   │
  │  Structure         │  OU, Forest, Tree │  Flat (no OUs)     │
  │  Auth type         │  NTLM, Kerberos   │  Token-based (JWT) │
  │  Device mgmt       │  Group Policy     │  Intune, CA        │
  │  Query             │  LDAP queries     │  Microsoft Graph   │
  │  Federation        │  AD FS            │  Built-in          │
  │  Schema            │  Extensible       │  Fixed + Extensions│
  │  Multi-tenant      │  No               │  Yes (B2B)         │
  └────────────────────┴───────────────────┴────────────────────┘

  HYBRID IDENTITY (connecting both worlds):
    On-Prem AD ──── Entra Connect Sync ────→ Entra ID
                   (or Cloud Sync)

    Sync options:
    • Password Hash Sync (PHS) — hash of hash sent to cloud [RECOMMENDED]
    • Pass-through Auth (PTA) — cloud asks on-prem to validate
    • Federation (AD FS) — full on-prem auth [LEGACY, avoid if possible]

═══════════════════════════════════════════════════════════════════════
PART 5: AZURE CLI — WORKING WITH ENTRA ID
═══════════════════════════════════════════════════════════════════════

  # ─── View your current identity ─────────────────────────────────
  az account show --query user.name -o tsv

  # ─── View tenant info ──────────────────────────────────────────
  az account show --query tenantId -o tsv

  # ─── List all users (first 10) ──────────────────────────────────
  az ad user list --query "[0:10].{Name:displayName, UPN:userPrincipalName}" -o table

  # ─── Create a user ─────────────────────────────────────────────
  az ad user create \
    --display-name "Test User" \
    --user-principal-name testuser@yourdomain.onmicrosoft.com \
    --password "P@ssw0rd1234!" \
    --force-change-password-next-sign-in true

  # ─── Create a security group ────────────────────────────────────
  az ad group create \
    --display-name "Architects" \
    --mail-nickname "architects"

  # ─── Add user to group ─────────────────────────────────────────
  USER_ID=$(az ad user show --id testuser@yourdomain.onmicrosoft.com --query id -o tsv)
  GROUP_ID=$(az ad group show --group "Architects" --query id -o tsv)
  az ad group member add --group $GROUP_ID --member-id $USER_ID

  # ─── Create a service principal (for CI/CD) ────────────────────
  az ad sp create-for-rbac \
    --name "sp-terraform-dev" \
    --role Contributor \
    --scopes /subscriptions/<sub-id>/resourceGroups/rg-dev

  # ─── List service principals ────────────────────────────────────
  az ad sp list --filter "displayName eq 'sp-terraform-dev'" --query "[].{Name:displayName, AppId:appId}" -o table

  # ─── Delete a user (cleanup) ────────────────────────────────────
  az ad user delete --id testuser@yourdomain.onmicrosoft.com

═══════════════════════════════════════════════════════════════════════
PART 6: TOKENS AND SSO — HOW AUTH ACTUALLY WORKS
═══════════════════════════════════════════════════════════════════════

  AUTHENTICATION FLOW (Simplified):
  ┌──────────┐    1. Login request    ┌──────────────┐
  │  USER    │ ─────────────────────→ │  ENTRA ID    │
  │  Browser │                        │  (IdP)       │
  │          │ ←───────────────────── │              │
  └──────────┘    2. ID Token + AT    └──────────────┘
       │                                    │
       │  3. Present Access Token           │
       ▼                                    │
  ┌──────────┐                              │
  │  APP /   │ ──── 4. Validate token ─────→│
  │  API     │                              │
  └──────────┘

  TOKENS:
  • ID Token: Who you are (name, email, tenant) — used by frontend
  • Access Token: What you can do — sent to APIs in Authorization header
  • Refresh Token: Get new access tokens without re-login

  SSO (Single Sign-On):
  • Sign in once → access all integrated apps
  • Entra ID supports 1000s of SaaS apps (Salesforce, AWS, etc.)
  • Protocol: SAML 2.0 or OIDC (OpenID Connect)

═══════════════════════════════════════════════════════════════════════
PART 7: COMMON MISTAKES
═══════════════════════════════════════════════════════════════════════

  MISTAKE 1: Confusing Entra ID with Active Directory
  ───────────────────────────────────────────────────
  WRONG: "Entra ID is just AD in the cloud"
  RIGHT: Completely different protocols (OAuth vs Kerberos),
         different structure (flat vs hierarchical), different arch

  MISTAKE 2: One service principal for everything
  ────────────────────────────────────────────────
  WRONG: Using a single SP with Owner role for all pipelines
  RIGHT: One SP per environment/workload with minimum required role
         Better yet: Use managed identities (no credentials!)

  MISTAKE 3: Ignoring guest user permissions
  ──────────────────────────────────────────
  WRONG: Inviting B2B guests and forgetting about them
  RIGHT: Use Access Reviews to periodically audit guest access
         Set guest user restrictions in External Collaboration Settings

═══════════════════════════════════════════════════════════════════════
PRACTICE EXERCISES
═══════════════════════════════════════════════════════════════════════

  EASY:
    → In the Azure Portal, navigate to Microsoft Entra ID
    → Find your tenant ID, primary domain, and license edition

  MEDIUM:
    → Using CLI, create a user, create a group, add user to group
    → Verify membership with: az ad group member check

  HARD:
    → Create a service principal with Contributor role scoped to
      a specific resource group. Then use that SP to create a
      storage account:
        az login --service-principal -u <appId> -p <password> --tenant <tenantId>
        az storage account create ...

═══════════════════════════════════════════════════════════════════════
QUICK QUIZ (5 Questions)
═══════════════════════════════════════════════════════════════════════

  Q1: What is the relationship between a tenant and subscriptions?
      a) 1 tenant = 1 subscription
      b) 1 tenant can have many subscriptions ✓
      c) Subscriptions are independent of tenants
      d) 1 subscription can have many tenants

  Q2: Which protocol does Entra ID use for authentication?
      a) Kerberos
      b) LDAP
      c) OAuth 2.0 / OIDC ✓
      d) NTLM

  Q3: What is the recommended hybrid identity method?
      a) AD FS Federation
      b) Pass-through Authentication
      c) Password Hash Sync ✓
      d) RADIUS

  Q4: What is a Service Principal?
      a) A human user with admin rights
      b) An identity for an app/service in a tenant ✓
      c) A special type of group
      d) An Azure subscription

  Q5: Which Entra ID edition includes PIM?
      a) Free
      b) P1
      c) P2 ✓
      d) Basic

═══════════════════════════════════════════════════════════════════════
INTERVIEW QUESTION
═══════════════════════════════════════════════════════════════════════

  Q: "Explain the difference between Azure AD (Entra ID) and
      on-premises Active Directory. When would you still need both?"

  STRONG ANSWER:
  "Entra ID is a cloud-native identity provider using modern protocols
   like OAuth 2.0 and OIDC, while AD DS uses Kerberos and LDAP in a
   hierarchical OU/Forest/Domain structure. They serve different
   architectures.

   You'd need both in hybrid scenarios:
   1. Legacy apps requiring Kerberos/NTLM authentication
   2. Windows domain-joined machines needing Group Policy
   3. On-premises file servers with NTFS permissions
   4. Network devices authenticating via RADIUS/LDAP

   We connect them using Entra Connect (or Cloud Sync) with Password
   Hash Sync as the recommended method. The goal is to use Entra ID
   as the primary identity provider and SSO gateway, while maintaining
   AD DS only for legacy workloads that can't migrate to modern auth."

═══════════════════════════════════════════════════════════════════════
  NEXT → 02_authentication_mfa.py (Authentication methods & MFA)
═══════════════════════════════════════════════════════════════════════
"""

print("LESSON 01: Microsoft Entra ID Fundamentals")
print("=" * 50)
print()
print("  Key Takeaways:")
print("  1. Entra ID = cloud identity provider (OAuth 2.0)")
print("  2. Tenant = organization boundary (1 tenant → many subs)")
print("  3. Identity types: User, Group, SP, Managed Identity")
print("  4. Always use P2 for enterprise (PIM + Identity Protection)")
print("  5. Hybrid = Entra Connect + Password Hash Sync")
print()
print("  NEXT → 02_authentication_mfa.py")
