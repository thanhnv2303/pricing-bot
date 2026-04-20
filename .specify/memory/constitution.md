<!--
Sync Impact Report
Version change: template -> 1.0.0
Modified principles: None; initial ratification from template placeholders
Added sections: Code Organization Standards; Development Workflow
Removed sections: Placeholder Section 2; Placeholder Section 3
Templates requiring updates:
- Updated: .specify/templates/plan-template.md
- Updated: .specify/templates/tasks-template.md
- Reviewed: .specify/templates/spec-template.md (no change required)
- Reviewed: .specify/extensions/git/commands/*.md (no change required)
Follow-up TODOs: None
-->
# Pricing Bot Constitution

## Core Principles

### I. Clear and Maintainable Code
All production code MUST be easy for a human maintainer to read, reason about,
and change. Names MUST describe intent, functions MUST have a single clear
responsibility, and complex logic MUST be broken into smaller units before
merge. Comments SHOULD explain non-obvious rationale, not restate code.

Rationale: maintainable code reduces defect risk and makes future pricing
logic changes cheaper and safer.

### II. Modular and Submodule Organization
Code MUST be organized into modules and submodules by responsibility. Domain
logic, infrastructure, integrations, interfaces, and tests MUST remain separated
unless a feature plan documents a specific reason to combine them. Module
boundaries MUST be explicit through imports, public functions, or documented
interfaces.

Rationale: clear module boundaries keep business logic understandable and
prevent unrelated concerns from accumulating in the same files.

### III. File Size Limit
Each source code file MUST remain below 300 code lines, excluding blank lines,
comments, generated code, vendored code, and machine-managed artifacts. If a
change would make a file reach or exceed 300 code lines, the implementation
MUST split that file into cohesive modules or submodules before completion.
Temporary exceptions MUST be recorded in Complexity Tracking with a follow-up
split plan.

Rationale: smaller files are easier to review, test, and modify without hidden
side effects.

### IV. Human-Readable Logic Flow
Feature logic MUST follow a readable control flow with minimal nesting, clear
data transformations, and explicit error paths. Implementations MUST avoid
hidden side effects, overly clever shortcuts, and mixed abstraction levels in a
single function or module.

Rationale: readable logic helps maintainers verify pricing behavior and detect
edge-case mistakes.

### V. Verified Change Safety
Every change MUST include verification appropriate to its risk: tests for
behavioral changes, static checks when available, and manual validation when
automation is not practical. Refactors MUST preserve existing behavior and
SHOULD be protected by regression tests before structural edits when behavior
is not already covered.

Rationale: maintainability improvements are only valuable when they do not
silently change working behavior.

## Code Organization Standards

Plans and implementations MUST describe the chosen module structure before
coding when a feature introduces new source areas or expands existing ones.
Files that approach the 300-code-line limit MUST be split by cohesive
responsibility, not by arbitrary line count.

Shared utilities MUST be reused before new helpers are added. New abstractions
MUST remove real duplication, isolate a meaningful boundary, or make complex
logic easier to understand. Features MUST NOT add organizational-only layers
that obscure straightforward control flow.

## Development Workflow

Implementation plans MUST pass the Constitution Check before Phase 0 research
and again after Phase 1 design. The check MUST confirm maintainability,
modular structure, file-size compliance, readable logic flow, and verification
strategy.

Task lists MUST include concrete tasks for module creation, submodule splits
when needed, and file-size review before completion. Reviewers MUST treat
violations of this constitution as blocking unless the plan records a justified
temporary exception and follow-up remediation.

## Governance

This constitution supersedes conflicting local habits and informal practices
for this repository. Amendments require updating this file, documenting the
version change in the Sync Impact Report, and synchronizing dependent Spec Kit
templates when principles affect plans, specs, or tasks.

Versioning follows semantic versioning. MAJOR changes remove or redefine
principles in a backward-incompatible way. MINOR changes add principles,
sections, or materially expanded guidance. PATCH changes clarify wording
without changing governance intent.

Compliance is reviewed during planning, task generation, implementation, and
code review. Any approved exception MUST identify the violated rule, the reason
it is necessary, the simpler alternative that was rejected, and the follow-up
needed to return to compliance.

**Version**: 1.0.0 | **Ratified**: 2026-04-20 | **Last Amended**: 2026-04-20
