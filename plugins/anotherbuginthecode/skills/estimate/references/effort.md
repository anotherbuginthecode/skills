# Implementation effort

Estimate the smallest pilot that could change the decision. Price the remaining rollout separately. Count reusable pilot work once. Derive packages from the proposed change and existing systems.

1. For each outcome identify the owner role, interfaces, data access, complexity driver, dependencies and acceptance check. Consider discovery and instrumentation, integration, exception handling, validation, security, adoption, monitoring and rollback only where they affect the work.
2. Anchor estimates to historical work, measured throughput, a supplier quote or a specific scoped engineering assumption. Explain the basis and the risk behind the high case. If the scope is too uncertain, estimate the investigation that resolves it and leave the rest open.
3. Use three-point PERT when supported. For optimistic, most likely and pessimistic person-days `O ≤ M ≤ P`, expected effort is `(O + 4M + P) / 6`. Sum by package and role. Show the low and high sums as scenarios. They carry no probability guarantee. Avoid adding contingency for a risk already priced in the high case.
4. Convert effort to elapsed time only with dependencies, available capacity by role, working days and external waits. Schedule the critical path and check shared bottlenecks. Include lead time and training in the adoption curve. Keep ongoing support in operating costs.
5. Apply the relevant day rate to each package. Distinguish internal opportunity cost and incremental cash outlay. Reconcile the cash portion with the one-off investment, including nonlabor setup. If ROI or payback is a constraint, compare the cost range with the maximum investment justified by projected operating savings over that window.

A three-point estimate is optional when better evidence exists. Use a supplied estimation method or a binding quote on its own terms. Never set person-days from a desired ROI.
