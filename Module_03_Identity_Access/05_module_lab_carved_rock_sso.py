"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  MODULE 03: IDENTITY ACCESS — CARVED ROCK ENTRA SSO LAB                     ║
║  Goal: add tenant-local OIDC sign-in to a VM and App Service application   ║
║  Time: 90-150 minutes                                                      ║
║  Cost: VM + existing public IP; Key Vault operations; App Service F1        ║
╚══════════════════════════════════════════════════════════════════════════════╝

Run this file to print the lab:

    python Module_03_Identity_Access/05_module_lab_carved_rock_sso.py

The full GitHub-ready guide is:

    docs/labs/module-03-carved-rock-sso.md
"""

print("""
MODULE 03 LAB — CARVED ROCK ENTRA SSO
=====================================

What you will build:

  Browser -> HTTPS -> VM/App Service -> Flask Carved Rock
                              |
                              +-> Microsoft Entra ID authorization code flow
                              +-> Managed Identity -> Key Vault client secret

Read the complete guide:

  docs/labs/module-03-carved-rock-sso.md

Minimum validation:

  1. /healthz returns {"app":"carved-rock-fitness","status":"ok","version":"v1"}
  2. /admin/dashboard redirects to /auth/login
  3. /auth/login redirects to your tenant's Microsoft sign-in endpoint
  4. /auth/callback completes and the dashboard displays your identity
  5. The VM SSH, app port, and HTTPS rules allow only your laptop IP

Cleanup:

  - Deallocate the VM when unused.
  - Delete test app registrations, expired secrets, and temporary NSG rules.
  - Delete the lab resource group only after confirming it is not shared.
""")
