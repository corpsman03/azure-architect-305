# ADR-001: Use Carved Rock as the evolving Azure learning application

## Status

Accepted

## Context

The curriculum needs one durable application whose weaknesses can be improved
module by module. A tiny demo app lacks realistic data, public/admin boundaries,
and enough components to demonstrate storage, messaging, databases, security,
monitoring, scale, and reliability.

## Decision

Use the Carved Rock Flask storefront as the versioned foundation. Keep the
application deployable to both an Azure VM and Azure App Service so each module
can compare IaaS and PaaS behavior using identical application code.

## Alternatives considered

| Alternative | Benefit | Reason not selected |
|---|---|---|
| Keep the Node health app | Minimal code | Too small to evolve through 29 modules |
| Create a new e-commerce app | Full control | Time spent building features instead of learning Azure |
| Separate app per module | Simple isolation | Loses continuity and architecture evolution history |

## Consequences

- Positive: realistic surfaces for compute, identity, storage, databases,
  messaging, observability, security, and scale.
- Positive: Git history and module logs show progress.
- Negative: Flask and SQLAlchemy add implementation complexity.
- Risk: the sample includes security and data-model limitations that must be
  documented and corrected as the modules progress.
