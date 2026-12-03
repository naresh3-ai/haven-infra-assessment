# Design Notes

## B2 — idempotency key

State exactly what key your `cost_tag_check.py` uses to decide a plan has already been
checked/reported on. Use the word "idempotency" in your explanation.

The exact idempotency key for a reported finding is the Terraform resource `address` within the
input plan. The checker keeps a `seen` set of addresses and emits each address at most once, even
if malformed or generated input repeats a resource change. Across invocations the checker is
stateless: it does not modify the plan or store a prior result, and the ordered result is a pure,
deterministic function of the unchanged plan. Therefore rerunning the same plan produces the same
addresses and exit code without accumulating or flipping a previous result.

## B3 — MCP wrapper

Which MCP transport did you use, and why? What can your tool access, and how did you limit
that? What input does it read that you don't control, and how do you handle it?

I used stdio because this is a single-user local tool. Cursor starts it on demand, communicates
over stdin/stdout, and stops it when the session closes. It needs no listening socket, deployed
service, or authentication surface.

The tool only reads plan files beneath `HAVEN_PLAN_ROOT`, which `.cursor/mcp.json` sets to the
workspace root. Relative paths are resolved beneath that root. Absolute paths are accepted only
when their fully resolved path remains inside it; resolving first also prevents symlink traversal.
The path must be a regular file and the file is limited to 10 MiB. The server does not write files,
run Terraform, invoke a shell, call AWS, or make network requests.

The caller controls both the path and the Terraform JSON. The server checks the path boundary,
file type and size, parses JSON without executing it, requires a top-level object, and delegates
structural validation to the same generic parser used by the CLI. Invalid input becomes an MCP
tool error rather than a partial or misleading compliance result.

## Any other decision with a non-obvious alternative

The CLI and MCP tool share `missing_landlord_account_tags()` instead of having the MCP wrapper
capture CLI output. This keeps one policy implementation while allowing the CLI to return an exit
code and the MCP tool to return a structured list of addresses. The project uses the official MCP
Python SDK v2 API and constrains the dependency to the v2 major version to avoid an unreviewed
breaking upgrade.
