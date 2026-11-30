# Security policy

Generated SVGs are self-contained and script-free. The CLI treats JSON scene fields as data and rejects executable markup and external resource references. GIF export accepts only a complete generated bundle whose HTML matches the installed renderer and manifest. These controls do not establish that third-party content or unreviewed scene data is trustworthy.

**Do not publish vulnerability details, proof-of-concept exploits or credentials in a public GitHub issue.** If the repository's [Private Vulnerability Reporting](https://github.com/dominno/animated-svg-infographics/security) feature is enabled, use it for a confidential report. Otherwise, contact the maintainer privately through an existing trusted channel; please do not infer that a new public issue is private.

Include the affected release/source commit, reproduction steps and impact. Availability and handling of a confidential channel must be verified before an official public release is advertised.
