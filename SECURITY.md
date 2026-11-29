# Security policy

## Supported versions

Security fixes target the current development line. Earlier snapshots are not
promised backports. Record the full commit and generator version in a report.
Maintenance is best effort; no acknowledgement or remediation SLA is promised.

## Reporting

Start from this repository's
[Security page](https://github.com/dominno/animated-svg-infographics/security).
If GitHub offers **Report a vulnerability**, use that private reporting form.
Do not put an exploit, credentials, confidential scene, or personal data into a
public issue.

If the private reporting button is unavailable, open an issue titled **Security
contact requested**, containing only a request for a private channel. Wait for
a maintainer to provide one before sharing sensitive details. The repository
does not currently document a separately verified security email address.
This policy does not imply that GitHub private reporting has been enabled.

In the private report, provide the affected commit/version, smallest reproduction,
impact, expected result, and any proposed correction. Coordinate public disclosure
after a private channel is established.

## Scope and boundaries

Scene fields are data: the runtime rejects unknown fields, invalid identifiers,
unsupported Unicode/control characters, oversized input, executable scene formats,
and unsafe output destinations. Generated text is escaped. Source links are
validated HTTP(S) records and are never fetched during generation.

The browser inspector blocks unexpected external requests and records attempted
requests as failures. Its reports describe measured inputs, not a certification
that arbitrary HTML is safe. Inspect bundles produced by a reviewed generator;
do not use the inspector as a sandbox for third-party active content.

Keep independent source scenes outside generated bundles. `--force` accepts only
a recognized format-1 manifest and preserves unrelated files, but it intentionally
replaces generated artifacts. See [architecture](docs/architecture.md) for write
semantics and [compatibility](.claude/skills/animated-svg-infographics/references/compatibility.md)
for rendering limits.

Before announcing a supported public release, the maintainer should verify a
working confidential report channel and record the real browser/CI outcome.


## Optional GIF export

The export adapter does not treat arbitrary HTML containing player element
IDs as trusted. Before starting Chromium, it verifies the generated bundle's
manifest and scene identities and re-renders the HTML with the installed
renderer. Modified or incompatible HTML is rejected. External requests
remain blocked during export. This does not make arbitrary third-party
HTML safe to open, and hashes alone are not a security signature.
