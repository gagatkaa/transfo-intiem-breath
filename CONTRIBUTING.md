# Contributing

How we keep this repository clean. Short version: **every change starts as an issue, lives on a branch, and lands on `dev` through a reviewed pull request.**

## Issues and the board

- Every piece of work is an issue: design, UX, research and code alike. Use the templates (Task, Research, Bug).
- Give each issue an **area** label (`design`, `ux`, `code`, `research`) and put it in the current sprint's **milestone**.
- Assign yourself when you start. One owner per issue.
- Track progress on the project board: **Backlog → To do → In progress → In review → Done**.

## Branches

We use two long-lived branches. Never commit to either of them directly.

| Branch | What it holds |
| --- | --- |
| `main` | Stable, presentable versions only. Updated at the end of each sprint. |
| `dev` | Integration branch. All finished work is merged here first. |

Branch from `dev` and name the branch after the issue:

```
<type>/<issue-number>-<short-description>
```

| Type | Use for |
| --- | --- |
| `feat/` | New functionality |
| `fix/` | Bug fixes |
| `proto/` | Technical experiments in `prototypes/` |
| `design/` | Design assets and visual identity |
| `docs/` | Research, concept and documentation |
| `chore/` | Setup, tooling, cleanup |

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

1. Open a PR into `dev` and link the issue (`Closes #12`).
2. Fill in the PR template, including screenshots or a short video for anything visual.
3. Ask at least one teammate for a review.
4. **Squash and merge** once approved, then delete the branch.

### Releasing to `main`

At the end of each sprint, the code lead opens a PR from `dev` into `main`, titled after the milestone (for example `release: Sprint 1 · Pitch deck`). Use a normal **merge commit** for this one, not squash, so `dev` and `main` stay in sync. After merging, tag the release on `main` (`sprint-1`, `sprint-2`, ...).

## Large files

Don't commit raw video, large renders or zips. Keep them in the shared drive and link them from the issue or PR. Final PDFs for school deadlines go in `deliverables/`.
