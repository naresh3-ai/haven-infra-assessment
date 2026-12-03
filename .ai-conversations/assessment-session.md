# AI conversation record

This file records the prompts, material AI responses, decisions, and corrections from the
assessment session. The narrated screen recording provides the continuous context.

## 0. Candidate caught an incorrect AI audit statement

**Incorrect AI output**

During the final checklist, the AI stated:

> `.ai-conversations/` — Directory does not exist yet.

**Candidate correction**

> Please check why this is still missing.

The candidate did not accept the checklist statement and asked for verification. A check including
hidden files showed that `.ai-conversations/` already existed with a tracked `.gitkeep`; what was
missing was a conversation-content file. The AI corrected its claim and added this record. This is
a concrete example of the candidate catching an inaccurate AI statement and requiring evidence
before accepting it.

## 1. Understand the assessment before editing

**Candidate prompt**

> Here I have been assigned this assessment. Please try to understand this project and give me
> an overview of the tasks first. Please don't change the code directly. We will do the tasks one
> by one once I understand them.

**AI output**

The AI read the repository and explained the work in this order:

1. Repair the Kubernetes manifests and capture before/after evidence.
2. Fill in `ASK.md` before implementing B1.
3. Implement the Property Manager access check.
4. Implement the generic Terraform cost-tag check.
5. Expose the cost-tag check through an MCP server.

It identified the domain boundary as:

`LandlordAccount -> Property -> Tenant -> ScreeningReport`

and explained that `landlord_account_id`, not `tenant_id`, is the billing and authorization
boundary.

## 2. Candidate corrected the AI's workflow assumption

**AI output / assumption**

The AI initially included creating or using a repository URL and asked whether this checkout
should be pushed to the candidate's own repository.

**Candidate correction**

> No need to commit and push to repo. We just need to do changes locally based on the tasks and
> validate each of them. We need to send the recorded video to the team.

**Result**

The AI accepted the correction and kept all work local. It did not commit or push anything.
This is the explicit place where the candidate rejected an AI workflow assumption and corrected
the approach.

## 3. B0 investigation and implementation

**Candidate direction**

Proceed locally and validate B0 using Docker, kubectl, and kind.

**AI findings**

- Docker was installed but its daemon was stopped.
- `kind` was not installed.
- The Deployment probed `/health`, but the service exposes `/healthz` and `/ready`.
- The Service routed to port 8081, but the process listens on port 8080.
- The `photo-api` service account received HTTP 403 when reading `haven-config`.

**AI changes accepted**

- Started Docker Desktop and installed `kind`.
- Changed liveness to `/healthz` and readiness to `/ready`.
- Changed the Service target port to 8080.
- Added least-privilege RBAC granting `get` only on ConfigMap `haven-config`.
- Added the before/after pod descriptions and B0 explanation.

**Validation output**

```text
{"service": "photo-api", "config": {"max_upload_mb": "25", "region": "us-east-1"}}
B0 OK (restarts: 0)
```

## 4. Questions before B1

**Candidate prompt**

> What are the best practices for account-wide versus property-assigned access, ambiguous data,
> exact ID comparison, cost-tag validation, and deterministic malformed-input handling?

**AI output accepted**

- Follow the supplied account-wide model because no manager-to-property assignment exists.
- Fail closed for missing or ambiguous relationships.
- Compare opaque IDs exactly.
- Require a non-blank `landlord_account_id`; do not substitute `tenant_id`.
- Keep output deterministic, deduplicated, and separate policy violations from input errors.

These questions and temporary assumptions were written to `ASK.md` before B1 implementation.

## 5. B1 access control

**Candidate prompt**

> Let's do as per the above approach.

**AI output / implementation**

The AI implemented report-to-tenant-to-property traversal and compared the property's
`landlord_account_id` with the Property Manager's account. Missing and duplicate relationship
records fail closed.

**Candidate scope review**

The candidate asked whether tenant-specific permissions should also be introduced. The AI pointed
out that the required function accepts a `PropertyManager`, and the supplied model does not define
a tenant-authentication actor. The candidate agreed to keep the implementation within assessment
scope instead of adding an unsupported authorization API.

**Validation output**

```text
4 passed
```

## 6. B1 cost-tag checker

**Candidate prompt**

> Let's proceed with B1 Part 2, the generic and idempotent Terraform cost-tag checker.

**AI output / implementation**

The AI added a pure generic parser and CLI wrapper. It checks create, update, and replacement
actions; detects taggability from the presence of `tags`; prefers `tags_all`; requires a non-blank
`landlord_account_id`; and emits each failing address once in stable plan order.

The tests modify a temporary copy of the supplied fixture and add an unknown resource type, proving
that parsing is not hardcoded to fixture resource addresses or types.

**Validation output**

```text
aws_s3_bucket.listing_media
aws_lambda_function.mls_feed_sync
aws_s3_bucket.scratch
exit_code=1
```

The non-zero exit is expected because the fixture intentionally contains policy violations.

## 7. AI command error caught during validation

**Incorrect AI-generated command behavior**

The first CLI validation wrapper used `status=$?`. In zsh, `status` is a read-only special
parameter, so the wrapper failed after the checker itself had run successfully:

```text
(eval):1: read-only variable: status
```

**Correction**

This was identified as an AI shell-wrapper error, not a failure in `cost_tag_check.py`. The
variable was changed to `exit_code`, and validation was rerun:

```text
exit_code=1
expected policy-violation exit confirmed
```

The candidate should call out this correction in the narration as an example of checking terminal
evidence instead of accepting an AI conclusion blindly.

## 8. MCP wrapper

**Candidate prompt**

> Please proceed with the MCP wrapper using the official Python SDK. Can we add a durable setup
> even though it is local-only?

**AI output / implementation**

The AI selected stdio because it is local, process-scoped, and requires no listening network port.
It added:

- The official MCP Python SDK v2 dependency.
- One `check_plan` MCP tool.
- A project-local `.cursor/mcp.json`.
- Workspace path confinement, symlink-safe resolution, regular-file checking, and a 10 MiB limit.
- In-memory protocol tests and a real stdio subprocess validation.

**Validation output**

```text
tools: ['check_plan']
missing: ['aws_s3_bucket.listing_media',
          'aws_lambda_function.mls_feed_sync',
          'aws_s3_bucket.scratch']
```

## 9. Final validation

```text
13 passed
{"service": "photo-api", "config": {"max_upload_mb": "25", "region": "us-east-1"}}
B0 OK (restarts: 0)
```

The protected source files under `service/`, plus `app/models.py`, `app/seed_data.py`, and
`fixtures/plan.json`, remained unchanged.
