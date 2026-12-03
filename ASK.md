# ASK.md

Fill this in before you write any B2 code.

List up to five questions you would ask the product owner about B2 (the access check and the
cost-tagging check). Next to each one, write the assumption you'll build on until you get an
answer.

| # | Question | Assumption I'll make |
|---|---|---|
| 1 | Does a Property Manager have access to every screening report under their landlord account, or only reports for properties explicitly assigned to that manager? | The current model has no property-to-manager assignment, so a Property Manager may access every report under their landlord account. |
| 2 | Should access be denied when relationship data is ambiguous, such as duplicate tenant or property IDs? | Fail closed: missing or non-unique records deny access. |
| 3 | Should landlord account IDs be compared exactly, or normalized for case and whitespace? | Treat IDs as opaque identifiers and require an exact match; do not normalize them. |
| 4 | For cost attribution, is any non-blank `landlord_account_id` acceptable, or must the value be checked against a registry of real landlord accounts? | The plan check validates presence only: any non-whitespace value passes because no authoritative account registry is available to this script. |
| 5 | What output contract should the cost-tagging check provide for automation (ordering and format), and should malformed Terraform JSON be treated as a policy failure or an execution error? | Emit missing resource addresses once each in stable plan order; treat unreadable or malformed input as an execution error with a non-zero exit code. |
