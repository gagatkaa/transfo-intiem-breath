# Contributing

How we keep this repository clean. Short version: **every change starts as an issue, lives on a branch, and lands on `dev` or `design` through a reviewed pull request.**

## Issues and the board

- Every piece of work is an issue: design, UX, research and code alike. Use the templates (Task, Research, Bug).
- Give each issue an **area** label (`design`, `ux`, `code`, `research`) and put it in the current sprint's **milestone**.
- Assign yourself when you start. One owner per issue.
- Track progress on the project board: **Backlog → To do → In progress → In review → Done**.

## Branches

We use three long-lived branches. Never commit to any of them directly.

| Branch | What it holds | Mostly touches |
| --- | --- | --- |
| `main` | The stable core. Updated only at the end of each sprint. | everything |
| `dev` | Code and technical prototypes | `src/`, `prototypes/` |
| `design` | Visual identity, assets, UX and documentation | `design/`, `docs/` |

Keeping `dev` and `design` to their own folders means they don't conflict when both merge into `main`.

Branch from `dev` for code work and from `design` for design, UX and docs work. Name the branch after the issue:

```
<type>/<issue-number>-<short-description>
```

| Type | Branch from | Use for |
| --- | --- | --- |
| `feat/` | `dev` | New functionality |
| `fix/` | `dev` | Bug fixes |
| `proto/` | `dev` | Technical experiments in `prototypes/` |
| `chore/` | `dev` | Setup, tooling, cleanup |
| `design/` | `design` | Design assets and visual identity |
| `ux/` | `design` | Flows, user tests, interaction design |
| `docs/` | `design` | Research, concept and documentation |

Example: `proto/12-touchdesigner-audio-reactive`

## Commits

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>: <what changed, in the imperative>
```

Examples:

```
feat: map microphone volume to LED brightness
docs: add target audience research
fix: stop projection flicker on startup
```

Keep commits small and focused. Write in English.

## Pull requests

1. Open a PR into the branch you started from (`dev` or `design`) and link the issue (`Closes #12`).
2. Fill in the PR template, including screenshots or a short video for anything visual.
3. Ask at least one teammate for a review.
4. **Squash and merge** once approved, then delete the branch.

### Releasing to `main`

At the end of each sprint, the code lead:

1. Opens two PRs into `main`, one from `dev` and one from `design`, titled after the milestone (for example `release(dev): Sprint 1 · Pitch deck`).
2. Merges both with a normal **merge commit**, not squash.
3. Tags the release on `main` (`sprint-1`, `sprint-2`, ...).
4. Merges `main` back into `dev` and `design`, so each branch has the other's work for the next sprint.

## Large files

Don't commit raw video, large renders or zips. Keep them in the shared drive and link them from the issue or PR. Final PDFs for school deadlines go in `deliverables/`.
