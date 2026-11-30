# HRVault - Incident Response Plan

## 1. Detection
Detect suspicious access using structured logs and automated alerts.

## 2. Containment
Temporarily restrict the affected account after investigation.
Preserve logs and identify affected resources.

## 3. Eradication
Identify the root cause and correct vulnerable code or configuration.

## 4. Recovery
Restore normal access after security regression tests pass.

## 5. Lessons learned
Document the incident, improve detection rules and update security tests.

## Incident scenario
An employee attempts to access another employee's record
and unauthorized administration functions.

Expected response:
HTTP 403, structured security logs, automated alerts,
investigation and documented remediation.
