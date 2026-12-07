---
doc_id: RB-AUTH-103
title: SSO Login Failures Runbook
type: runbook
owner: Identity Team
last_reviewed: 2026-08-25
---
# SSO Login Failures Runbook

## Symptoms

Users at a single customer cannot sign in through SAML single sign-on, while password sign-in for other customers works. The login page shows a generic failure and an error code beginning with AUTH-11.

## Error Codes

AUTH-1107 means the SAML assertion was rejected because of clock skew: the timestamp from the customer's identity provider differs from our clock by more than 5 minutes. AUTH-1112 means the customer's signing certificate has expired. AUTH-1120 means the audience value in the assertion does not match the tenant's configured entity ID. AUTH-1131 means the user was authenticated but is not assigned to any workspace.

## Fixing Clock Skew

Ask the customer's administrator to confirm that their identity provider host is synchronized with NTP. The tolerance cannot be raised above 5 minutes for any tenant. Once their clock is corrected, sign-in recovers without any change on our side.

## Rotating an Expired Certificate

The customer administrator uploads the new certificate under Settings, then Security, then Single Sign-On. If the administrator is locked out because SSO is the only sign-in method, verify their identity through the account's registered security contact and then enable the 60-minute recovery bypass: `brightctl sso bypass --tenant <tenant-id> --minutes 60`. Never upload a certificate on the customer's behalf.

## Audience Mismatch

Compare the entity ID shown in the tenant's SSO settings with the audience configured in the customer's identity provider. The value is case-sensitive and must not have a trailing slash. This error is most common after a customer renames their workspace.

## Escalation

If more than one customer reports SSO failures within 15 minutes, treat it as a platform problem: declare an incident and page the Identity Team on-call engineer. Do not continue per-customer troubleshooting until the incident commander confirms the platform is healthy.
