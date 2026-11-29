# Support

Use [GitHub Issues](https://github.com/dominno/animated-svg-infographics/issues)
for usage questions, reproducible bugs, and focused feature proposals. Check the
[README](README.md), [scene contract](.claude/skills/animated-svg-infographics/references/scene-schema.md),
and [installation guide](.claude/skills/animated-svg-infographics/references/installation.md)
first. Security-sensitive reports follow [SECURITY.md](SECURITY.md).

Include the generator version (`asvg.py --version`), operating system, Python
version, command, expected result, actual diagnostic, and a small scene that
reproduces the issue. For rendering problems, identify the browser/viewer and
attach a static or captured frame and the relevant inspection status. Remove
confidential content, credentials, and personal data before sharing a reproduction.

Maintenance is best effort. There is no guaranteed response time, support SLA,
or long-term-support branch. The current development line is maintained; older
snapshots remain available for rollback without a promise of backported fixes.
The [release policy](docs/releases.md) explains source pinning and verification.

Feature requests should describe the audience, explanation task, current obstacle,
and an example of the desired result. Changes should preserve a small offline
runtime and the hexagonal dependency direction. Large additions such as video
composition or arbitrary SVG import require a separate design discussion.
