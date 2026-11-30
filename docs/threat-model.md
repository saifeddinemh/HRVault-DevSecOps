# HRVault - STRIDE Threat Model

| Threat | Risk | Countermeasure |
|---|---|---|
| Spoofing | Account impersonation | Authentication and password hashing |
| Tampering | Unauthorized data modification | RBAC and CSRF protection |
| Repudiation | Denial of malicious activity | Structured logs and correlation IDs |
| Information Disclosure | Salary and employee data leakage | Ownership checks and network isolation |
| Denial of Service | Resource exhaustion | Kubernetes resource limits |
| Elevation of Privilege | Unauthorized administrative access | RBAC and restricted Pod Security |

## Sensitive assets

- Employee salaries
- User credentials
- Session keys
- Database credentials
- Leave requests

## Trust boundaries

- User to web application
- Web application to PostgreSQL
- GitHub Actions to build environment
- Kubernetes workloads to cluster resources
