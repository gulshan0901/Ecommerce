# Architecture house rules

- UI components render data; API calls belong in route handlers or service modules.
- Validate untrusted input at the system boundary with an explicit schema.
- Server-only credentials and privileged clients must never enter client components.
- Prefer existing shared components and utilities over feature-local duplication.
- Behavior changes require focused tests, including failure and authorization paths.

