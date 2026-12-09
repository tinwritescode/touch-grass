---
name: babysit
description: Keep pull requests moving without the user watching. Wait on CI and review bots and fix what fails, or find teammates' comments on the user's PRs and Linear tickets that still need an answer. Use for "babysit", "watch this PR", "monitor CI", "babysit comments", "find unanswered comments", or any GitHub comment the agent leaves.
---

# Babysit

| The user wants | Read |
| --- | --- |
| A PR watched through CI and review bots until it is ready | [babysit-pr](references/babysit-pr/babysit-pr.md), [babysit playbook](references/playbooks/babysit.md) |
| Unanswered teammate comments found and fixed, replied to, or raised | [babysit-comments](references/babysit-comments/babysit-comments.md) |
| Bot review comments sorted into real and noise | [bugbot-triage](references/bugbot-triage.md) |

Read [leaving-pr-comments](references/leaving-pr-comments.md) before posting any comment on GitHub.

Waiting runs through the bundled scripts (`references/babysit-pr/scripts/pr-wait`, `references/babysit-comments/scripts/scan-comments`), not `sleep` loops. Automated reviews of teammates' PRs are the separate `pr-review-bot` skill.
