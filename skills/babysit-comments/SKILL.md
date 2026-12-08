---
name: babysit-comments
description: Find teammates' comments you have not answered on your PRs and their Linear tickets, then fix, reply, or ask. Use when the user asks to babysit comments, or to find missed or unanswered comments.
---

# Babysit Comments

Sweep every PR the user opened for **missed comments**: a teammate asked,
flagged, or reported something, and nobody answered. Settle each one: fix it,
show it is already fixed, decline it with a reason, or ask the user.

## 1. Scan

Run `scripts/scan-comments` from this skill's directory (use its absolute
path). Pass `--owner <org>` when the user names one.

It prints a JSON array of missed comments from the user's open PRs, PRs merged
in the last 7 days, and the Linear tickets named in their titles and branches.
It drops bots, bot commands, and comments the user reacted to. Each item
carries the URL, author, full body, earlier thread messages, and the ids needed
to reply or react. A Linear item also carries `myLater`, your newest comment on
the ticket after it; when that answers the item, it needs no reply.

No items: report that nothing was missed and stop.

## 2. Validate

For every item, read the whole thread at its URL and the code it points at.
Then find out whether it is already fixed. Look in this order:

1. The PR head: commits after the comment, and the current code at the path.
2. The default branch.
3. The user's other open PRs. Search them by ticket key, file, and symbol.

Reproduce the reported problem on the current code when it is a bug claim. A
reviewer can be wrong. A finding is real only once the code or a repro shows
it.

Sort each item into exactly one bucket:

- **Already fixed**: a commit already settles it. Note the SHA and the proof.
- **Straightforward**: one fix is clearly right, and a test or repro can prove
  it.
- **Judgement call**: product behaviour, user-facing copy, scope, a
  disagreement with the reviewer, a security or infra tradeoff, or more than
  one valid fix.
- **No reply needed**: an acknowledgement, a QA pass, "LGTM", or a question
  already answered elsewhere in the thread.
- **Wrong**: the code or a repro shows the claim does not hold.

Done when every item has a bucket and the evidence for it.

## 3. Ask

Put every judgement call to the user in one round with the `grilling` skill.
Give each the comment link, what you found, the options, and your
recommendation. Wait for the answers. Items the user decides become
straightforward, wrong, or no reply needed.

In T3 Code, call `unwatch_pull_request` on any PR this thread watches before
you ask.

## 4. Fix

For each straightforward item, work on that PR's branch in its own worktree
(`wt switch <branch>` when worktrunk is installed). Group a PR's fixes so it
gets one push.

- Write a test that fails on the reported problem. Make it pass with the
  smallest change. Where no honest test exists, keep a repro that shows
  before and after.
- Run the repo's own checks for the touched code.
- Commit with the comment link in the message, then push. Use a plain push,
  never a force push.
- A PR that already merged gets its fix in a new PR off the default branch
  (`file-pr` skill).
- When the fix changes what the PR does, update the PR body to match.

Never merge, enable auto-merge, or push to the default branch.

## 5. Reply

Answer every item where it was asked: the review thread, the PR, or the
Linear thread. Follow the `leaving-pr-comments` skill. Linear replies use the
same one-line attribution.

- **Already fixed** or **fixed now**: the SHA, what changed, and the proof (the
  test that failed before and passes now, or the repro output).
- **Wrong**: the evidence, stated plainly, and what would change your mind.
- **No reply needed**: react with 👀 and post nothing.
- Name any risk left open, and who would own it.

Leave human reviewers' threads unresolved: resolving belongs to them.

How to reply or react:

| Item | Reply | React |
|---|---|---|
| `thread` | `gh api repos/<repo>/pulls/<pr>/comments/<replyToId>/replies -F body=@<file>` | `gh api graphql -f query='mutation($id:ID!){addReaction(input:{subjectId:$id,content:EYES}){reaction{content}}}' -f id=<nodeId>` |
| `comment`, `review` | `gh pr comment <prUrl> --body-file <file>` | same, with `nodeId` |
| `linear-thread` | `linear issue comment add <ticket> --parent <parentId> --body-file <file>` | `linear api 'mutation { reactionCreate(input: {commentId: "<commentId>", emoji: "eyes"}) { success } }'` |

## 6. Confirm

Run the scan again. Done when every item left is a judgement call waiting on
the user. Everything else was answered, so it drops out.

After pushing, watch each pushed PR's CI with the `babysit-pr` skill.

Report one line per item: the link, the bucket, and the outcome (the SHA and
proof, the reply link, or the question still open).
