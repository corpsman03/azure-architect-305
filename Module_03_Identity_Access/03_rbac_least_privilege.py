"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  LESSON 03 — RBAC & Least Privilege                                        ║
║  Giving the right people the right access at the right scope               ║
╚══════════════════════════════════════════════════════════════════════════════╝

WHAT IS RBAC? (Baby Explanation)
════════════════════════════════

  Think of a HOTEL KEY CARD system:
    - Room guest: Can open their room only
    - Housekeeper: Can open rooms on their floor
    - Manager: Can open all rooms + offices
    - Security: Can open everything including the vault

  Each person gets a ROLE that controls exactly what they can do.
  Nobody gets MORE access than they need.

  This is LEAST PRIVILEGE:
  "Give the MINIMUM permissions needed to do the job. No more."

WHY IT MATTERS:
═══════════════

  ┌─────────────────────────────────────────────────────────────────┐
  │  If a developer with Owner role gets compromised:              │
  │    → Attacker can DELETE every resource in the subscription    │
  │    → Attacker can CHANGE access for all other users            │
  │    → Attacker can EXFILTRATE all data                          │
  │                                                                │
  │  If that same developer had Contributor role:                  │
  │    → Can't change access (no role assignment ability)          │
  │                                                                │
  │  If they had a custom "App Deployer" role:                     │
  │    → Can only deploy — can't even read secrets                 │
  └─────────────────────────────────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════
PART 1: RBAC FUNDAMENTALS — WHO + WHAT + WHERE
═══════════════════════════════════════════════════════════════════════

  RBAC has THREE components:

  ROLE ASSIGNMENT = WHO (Security Principal)
                  + WHAT (Role Definition)
                  + WHERE (Scope)

  ┌──────────────────────────────────────────────────────────┐
  │                                                          │
  │    WHO?               WHAT?              WHERE?          │
  │  ┌──────────┐      ┌──────────┐      ┌──────────────┐   │
  │  │  User    │  +   │  Role    │  at  │  Scope       │   │
  │  │  Group   │      │  Reader  │      │  Subscription│   │
  │  │  SP      │      │  Contrib │      │  RG          │   │
  │  │  MI      │      │  Owner   │      │  Resource    │   │
  │  └──────────┘      └──────────┘      └──────────────┘   │
  │                                                          │
  └──────────────────────────────────────────────────────────┘

  SCOPE HIERARCHY (roles INHERIT downward):
  ──────────────────────────────────────────
  Management Group
    └── Subscription
         └── Resource Group
              └── Resource

  Example: Reader at Subscription → can read ALL resource groups
           and ALL resources in that subscription

═══════════════════════════════════════════════════════════════════════
PART 2: BUILT-IN ROLES — THE BIG 4 + KEY ROLES
═══════════════════════════════════════════════════════════════════════

  THE BIG 4 FUNDAMENTAL ROLES:
  ┌─────────────────┬───────────────────────────────────────────────┐
  │  ROLE            │  WHAT IT CAN DO                               │
  ├─────────────────┼───────────────────────────────────────────────┤
  │  Owner           │  Full access + manage role assignments        │
  │                  │  ⚠️ DANGEROUS — gives away access             │
  ├─────────────────┼───────────────────────────────────────────────┤
  │  Contributor     │  Full access EXCEPT role assignments          │
  │                  │  Can create, update, delete resources         │
  │                  │  Can NOT grant access to others               │
  ├─────────────────┼───────────────────────────────────────────────┤
  │  Reader          │  View all resources (read-only)               │
  │                  │  Can NOT make any changes                     │
  ├─────────────────┼───────────────────────────────────────────────┤
  │  User Access     │  ONLY manage role assignments                 │
  │  Administrator   │  Can NOT create/delete resources              │
  │                  │  Used to delegate access management           │
  └─────────────────┴───────────────────────────────────────────────┘

  KEY SERVICE-SPECIFIC ROLES:
  ┌───────────────────────────────────┬─────────────────────────────┐
  │  ROLE                             │  USE CASE                   │
  ├───────────────────────────────────┼─────────────────────────────┤
  │  Virtual Machine Contributor      │  Manage VMs (not network)   │
  │  Network Contributor              │  Manage networking          │
  │  Storage Blob Data Contributor    │  Read/write blob data       │
  │  Storage Blob Data Reader         │  Read-only blob data        │
  │  Key Vault Secrets Officer        │  Manage KV secrets          │
  │  Key Vault Crypto Officer         │  Manage KV keys             │
  │  AcrPush / AcrPull               │  Push/Pull container images │
  │  Monitoring Contributor           │  Manage monitoring config   │
  │  Monitoring Reader                │  Read monitoring data       │
  │  SQL DB Contributor               │  Manage SQL DBs (not access)│
  │  Cosmos DB Account Reader         │  Read Cosmos DB metadata    │
  └───────────────────────────────────┴─────────────────────────────┘

  DATA PLANE vs CONTROL PLANE:
  ─────────────────────────────
  Control Plane = Azure Resource Manager (manage resources)
    Example: Create a storage account, delete a VM

  Data Plane = Access data INSIDE the resource
    Example: Read blobs, query a database, get secrets

  IMPORTANT: "Contributor" gives control-plane access but NOT
  necessarily data-plane access!

  Example:
    Storage Account Contributor → can create/delete storage accounts
    Storage Blob Data Contributor → can read/write actual blob DATA

    You need BOTH if someone needs to manage AND use storage.

═══════════════════════════════════════════════════════════════════════
PART 3: ROLE ASSIGNMENTS — AZURE CLI
═══════════════════════════════════════════════════════════════════════

  # ─── List all role assignments on a subscription ────────────────
  az role assignment list \
    --subscription "your-sub-id" \
    --query "[].{Principal:principalName, Role:roleDefinitionName, Scope:scope}" \
    -o table

  # ─── Assign Reader role to a user on a resource group ──────────
  az role assignment create \
    --assignee "manish@company.com" \
    --role "Reader" \
    --scope "/subscriptions/<sub-id>/resourceGroups/rg-prod"

  # ─── Assign role to a GROUP (preferred over individual users) ──
  GROUP_ID=$(az ad group show --group "SRE-Team" --query id -o tsv)
  az role assignment create \
    --assignee $GROUP_ID \
    --role "Contributor" \
    --scope "/subscriptions/<sub-id>/resourceGroups/rg-dev"

  # ─── Assign role at resource level (most restrictive scope) ────
  STORAGE_ID=$(az storage account show --name mystorageacct --query id -o tsv)
  az role assignment create \
    --assignee "manish@company.com" \
    --role "Storage Blob Data Reader" \
    --scope $STORAGE_ID

  # ─── Remove a role assignment ──────────────────────────────────
  az role assignment delete \
    --assignee "manish@company.com" \
    --role "Reader" \
    --scope "/subscriptions/<sub-id>/resourceGroups/rg-prod"

  # ─── List all built-in roles ────────────────────────────────────
  az role definition list --query "[?roleType=='BuiltInRole'].{Name:roleName, Description:description}" -o table

  # ─── Check what actions a role has ─────────────────────────────
  az role definition list --name "Contributor" --query "[0].{Actions:permissions[0].actions, NotActions:permissions[0].notActions}" -o json

═══════════════════════════════════════════════════════════════════════
PART 4: CUSTOM ROLES
═══════════════════════════════════════════════════════════════════════

  WHEN TO CREATE CUSTOM ROLES:
  • Built-in roles are too broad (Contributor gives too much)
  • Built-in roles are too narrow (no single role fits)
  • You need a very specific combination of permissions

  CUSTOM ROLE STRUCTURE:
  ┌──────────────────────────────────────────────────────────┐
  │  {                                                       │
  │    "Name": "VM Operator",                                │
  │    "Description": "Can start/stop/restart VMs only",     │
  │    "Actions": [                                          │
  │      "Microsoft.Compute/virtualMachines/start/action",   │
  │      "Microsoft.Compute/virtualMachines/restart/action", │
  │      "Microsoft.Compute/virtualMachines/deallocate/action│",
  │      "Microsoft.Compute/virtualMachines/read",           │
  │      "Microsoft.Resources/subscriptions/resourceGroups/  │
  │       read"                                              │
  │    ],                                                    │
  │    "NotActions": [],                                     │
  │    "DataActions": [],                                    │
  │    "AssignableScopes": [                                 │
  │      "/subscriptions/<sub-id>"                           │
  │    ]                                                     │
  │  }                                                       │
  └──────────────────────────────────────────────────────────┘

  # ─── Create custom role from JSON file ─────────────────────────
  az role definition create --role-definition @vm-operator-role.json

  # ─── Update an existing custom role ────────────────────────────
  az role definition update --role-definition @vm-operator-role-v2.json

  # ─── Delete a custom role ───────────────────────────────────────
  az role definition delete --name "VM Operator"

  PERMISSION REFERENCE:
  • Actions = control-plane operations allowed
  • NotActions = subtract from Actions (deny list)
  • DataActions = data-plane operations (e.g., read blobs)
  • NotDataActions = subtract from DataActions

  Effective permissions = Actions - NotActions
  Effective data perms  = DataActions - NotDataActions

═══════════════════════════════════════════════════════════════════════
PART 5: BEST PRACTICES — THE RBAC GOLDEN RULES
═══════════════════════════════════════════════════════════════════════

  RULE 1: Assign roles to GROUPS, not individuals
  ─────────────────────────────────────────────────
  ❌ az role assignment create --assignee manish@...
  ✅ az role assignment create --assignee <group-id>

  Why: New team member? Add to group. Done.
       Person leaves? Remove from group. Done.
       Audit? Check group membership.

  RULE 2: Use the NARROWEST scope possible
  ─────────────────────────────────────────
  ❌ Contributor at subscription level
  ✅ Contributor at resource group level
  ✅✅ Specific role at resource level

  RULE 3: Prefer built-in roles over custom
  ──────────────────────────────────────────
  Custom roles = maintenance burden
  Only create custom when NO built-in role fits

  RULE 4: No permanent Owner/Contributor at subscription
  ──────────────────────────────────────────────────────
  Use PIM for eligible (just-in-time) assignments instead
  (Covered in Lesson 05)

  RULE 5: Audit regularly
  ────────────────────────
  az role assignment list --all --query "[?principalType=='User']" -o table
  Look for: Orphaned assignments, over-privileged users, direct user assignments

═══════════════════════════════════════════════════════════════════════
PART 6: DENY ASSIGNMENTS AND AZURE POLICY
═══════════════════════════════════════════════════════════════════════

  DENY ASSIGNMENTS:
  ──────────────────
  • Can't be created by users directly
  • Created by Azure Blueprints and managed apps
  • DENY takes priority over any role assignment
  • Used to protect Blueprint-deployed resources

  RBAC vs AZURE POLICY:
  ──────────────────────
  ┌───────────────────┬────────────────────────────────────┐
  │  RBAC              │  Azure Policy                      │
  ├───────────────────┼────────────────────────────────────┤
  │  WHO can do WHAT  │  WHAT is allowed to exist          │
  │  Access control   │  Compliance enforcement            │
  │  "Can Manish      │  "VMs must have tags"              │
  │   create VMs?"    │  "Only allowed regions"            │
  │  Additive (allow) │  Deny + Audit + Modify             │
  └───────────────────┴────────────────────────────────────┘

  They work TOGETHER:
  RBAC says: "Yes, Manish CAN create VMs" (he has Contributor)
  Policy says: "But only in East US and only with tags" (compliance)

═══════════════════════════════════════════════════════════════════════
PART 7: COMMON MISTAKES
═══════════════════════════════════════════════════════════════════════

  MISTAKE 1: Assigning Owner to fix "permission denied" errors
  ────────────────────────────────────────────────────────────
  WRONG: "Just give them Owner so it works"
  RIGHT: Investigate what specific action failed:
         az monitor activity-log list --query "[?authorization.action]"
         Then assign the minimum role that includes that action

  MISTAKE 2: Confusing Contributor with data access
  ────────────────────────────────────────────────
  WRONG: "Contributor can read Key Vault secrets"
  RIGHT: Contributor = control plane only. Need separate data-plane
         role like "Key Vault Secrets User" for reading secrets

  MISTAKE 3: Direct user assignments everywhere
  ──────────────────────────────────────────────
  WRONG: 50 individual role assignments across subscriptions
  RIGHT: Create groups by function:
         "rg-prod-readers" → Reader on rg-prod
         "rg-prod-deployers" → Contributor on rg-prod
         Add/remove users from groups

═══════════════════════════════════════════════════════════════════════
PRACTICE EXERCISES
═══════════════════════════════════════════════════════════════════════

  EASY:
    → List all role assignments on your subscription
    → Find what permissions "Contributor" role has vs "Owner"

  MEDIUM:
    → Create a group called "Dev-Readers"
    → Assign Reader role scoped to a resource group
    → Add a test user to the group and verify they can only read

  HARD:
    → Create a custom role "Storage Blob Viewer" that can ONLY:
      - Read storage accounts (control plane)
      - Read blob data (data plane)
      - List containers
    → Test it by assigning to a user and verifying they can
      read blobs but NOT create/delete them

═══════════════════════════════════════════════════════════════════════
QUICK QUIZ (5 Questions)
═══════════════════════════════════════════════════════════════════════

  Q1: What is the difference between Owner and Contributor?
      a) Owner can delete, Contributor can't
      b) Owner can manage role assignments, Contributor can't ✓
      c) Owner can read, Contributor can write
      d) No difference

  Q2: If you assign Reader at Subscription scope, what happens?
      a) User can read only the subscription resource
      b) User can read all resource groups and resources below ✓
      c) User must be assigned Reader at each RG separately
      d) User gets Contributor on child resources

  Q3: What is the recommended way to assign RBAC?
      a) Direct user assignment
      b) Group-based assignment ✓
      c) Service principal assignment
      d) Management group assignment

  Q4: "Contributor" role gives data-plane access to Key Vault?
      a) Yes, full access
      b) Yes, read-only
      c) No, need separate Key Vault data role ✓
      d) Only with a custom role

  Q5: Where do custom role permissions come from?
      a) Actions + NotActions + DataActions + NotDataActions ✓
      b) Only Actions
      c) Only DataActions
      d) Inherited from built-in roles

═══════════════════════════════════════════════════════════════════════
INTERVIEW QUESTION
═══════════════════════════════════════════════════════════════════════

  Q: "A developer says they need Owner role on production.
      How do you handle this?"

  STRONG ANSWER:
  "I would never grant standing Owner access to production. Instead:

   1. INVESTIGATE: What specific operation are they trying to perform?
      Check activity logs for the denied action.

   2. MINIMUM ROLE: If they need to deploy apps, Contributor scoped
      to the specific resource group is usually sufficient.
      If they need to manage access, use User Access Administrator
      with a condition limiting which roles they can assign.

   3. SCOPE: Never at subscription level. Scope to the narrowest
      resource group or resource.

   4. JUST-IN-TIME: Use PIM to make them 'eligible' for Contributor.
      They activate it when needed (with justification and approval),
      and it auto-expires after 8 hours.

   5. GROUPS: Create an 'rg-prod-deployers' group with Contributor
      role via PIM. Add the developer to the group.

   6. AUDIT: Set up alerts for high-privilege activations.
      Conduct quarterly access reviews."

═══════════════════════════════════════════════════════════════════════
  NEXT → 04_managed_identity_key_vault.py (Managed Identity + Key Vault)
═══════════════════════════════════════════════════════════════════════
"""

print("LESSON 03: RBAC & Least Privilege")
print("=" * 50)
print()
print("  Key Takeaways:")
print("  1. Role Assignment = WHO + WHAT + WHERE")
print("  2. Big 4: Owner, Contributor, Reader, User Access Admin")
print("  3. Control plane != Data plane (Contributor != blob access)")
print("  4. Assign to GROUPS, not individual users")
print("  5. Use the narrowest scope possible")
print()
print("  NEXT → 04_managed_identity_key_vault.py")
