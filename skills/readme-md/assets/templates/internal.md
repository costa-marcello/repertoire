# Internal Project README Template

For team codebases, services, and internal tools. Delete every section with nothing real to say,
and link to a doc that already covers one. Name secrets and where to get them, never their values.

---

# [Service or Project Name]

[What it does, why it exists, and where it fits]

**Team**: [Team name or channel] | **On-call**: [Rotation or contact]

## Dependencies

- **Upstream**: [Services this depends on]
- **Downstream**: [Services that depend on this]

## Local Setup

[Required tools with versions, and the access a new starter must request]

| Variable | Purpose | Where to get it |
|----------|---------|-----------------|
| `[NAME]` | [What it controls] | [Vault or owner] |

```bash
[Commands to run it, then one that shows it works]
```

```bash
[Test command]
```

## Architecture

[How a request or job flows through it, or a link to the design doc]

| Path | Purpose |
|------|---------|
| `[path]` | [What it does] |

## Deployment

[How to deploy and roll back, or a link. Environments, if there is more than one.]

## Runbooks

### [Common task]

[Steps]

## Troubleshooting

### [Symptom, as the reader sees it]

[Cause, then fix]

## Contributing

[Link to the team's review process]
