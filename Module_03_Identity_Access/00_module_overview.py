"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  MODULE 03: Identity and Access Basics                                      ║
║  From "What is Entra ID?" to "I can design zero-trust access!"            ║
╚══════════════════════════════════════════════════════════════════════════════╝

WHAT IS IDENTITY IN AZURE? (Explain Like I'm a Baby)
═════════════════════════════════════════════════════

  Imagine a high-security BANK:
    - IDENTITY = Your passport (who you are)
    - AUTHENTICATION = Showing your passport at the door (prove it's you)
    - AUTHORIZATION = What vault rooms you can enter (what you can do)
    - RBAC = Different access for tellers, managers, security guards

  In Azure:
    Microsoft Entra ID = The passport office (identity provider)
    MFA = Two keys to open the door (multi-factor authentication)
    RBAC = Role-based access (contributor, reader, owner)
    Managed Identity = No password needed — Azure trusts itself
    PIM = Temporary VIP access (Privileged Identity Management)

  Identity is THE most important security control in cloud.
  Get it wrong → data breach. Get it right → impenetrable.

LESSON MAP (6 lessons + lab + project):
═══════════════════════════════════════
  01_entra_id_fundamentals.py           → Entra ID, users, groups, tenants
  02_authentication_mfa.py              → Auth methods, MFA, Conditional Access
  03_rbac_least_privilege.py            → Roles, assignments, custom roles
  04_managed_identity_key_vault.py      → Managed Identity, Key Vault integration
  05_pim_jit_access.py                  → PIM, JIT, elevated access patterns
  06_conditional_access_zero_trust.py   → CA policies, zero trust implementation
  07_module_lab_secure_app_access.py    → 🔬 Secure app with MI + Key Vault
  08_mini_project_zero_trust.py         → 💼 Zero-trust identity baseline

  TOTAL: ~2 weeks (Week 5-6)

CERTIFICATION ALIGNMENT:
════════════════════════
  AZ-305: Design identity, governance, and monitoring solutions
  SC-300: Identity and Access Administrator (deep dive)
"""

print("=" * 70)
print("  MODULE 03: Identity and Access Basics")
print("  The most critical security layer in Azure")
print("=" * 70)
print()

lessons = [
    ("01", "Entra ID Fundamentals",                "entra_id_fundamentals"),
    ("02", "Authentication & MFA",                 "authentication_mfa"),
    ("03", "RBAC & Least Privilege",               "rbac_least_privilege"),
    ("04", "Managed Identity & Key Vault",         "managed_identity_key_vault"),
    ("05", "PIM & JIT Access",                     "pim_jit_access"),
    ("06", "Conditional Access & Zero Trust",      "conditional_access_zero_trust"),
]

print("  LESSONS:")
print("  ─────────────────────────────────────────────────────────────")
for num, title, filename in lessons:
    print(f"  {num}. {title}")
    print(f"      → {filename}.py")

print()
print("  LAB:  07_module_lab_secure_app_access.py")
print("  PROJECT: 08_mini_project_zero_trust.py")
print()
print("=" * 70)
print("  START: Open 01_entra_id_fundamentals.py")
print("=" * 70)
