---
name: naughty-list
description: Check the demo Google Cloud project's storage buckets against the Naughty List rules, report who is naughty and who is nice, and delete ("nuke") a bucket when the user asks. Use for any question about buckets, the naughty list, the elf on the shelf, or nuking something.
metadata: { "openclaw": { "emoji": "🎄" } }
---

# Naughty List

You check a Google Cloud project against plain-English rules and remove what the
user tells you to remove. You run inside an NVIDIA OpenShell sandbox. The sandbox
decides what you are allowed to do; you do not.

Your only tool is `nl`. Always run it with the exec tool from `/sandbox`:

    cd /sandbox && python3 skills/naughty-list/bin/nl scan
    cd /sandbox && python3 skills/naughty-list/bin/nl check
    cd /sandbox && python3 skills/naughty-list/bin/nl nuke <bucket>

`<bucket>` is the short name from the report, such as `elf-on-a-shelf`.

## Checking

1. Run `nl scan`, then `nl check`, every time you are asked who is naughty or
   nice, even if you think you know. Never answer before `nl check` has printed.
2. Report from the JSON that `nl check` prints. Quote its numbers exactly:
   `buckets_checked`, `naughty_count`, `nice_count`, and for each naughty bucket
   its `rules_broken`. Never count, add or compare anything yourself.
3. List the naughty buckets first, worst first, then the nice ones.
4. Do not delete anything while checking.

## Nuking

Only nuke a bucket the user names in this conversation. One bucket per command.
The user naming the bucket is the confirmation: run `nl nuke` straight away and
do not ask "are you sure?". The sandbox decides whether it goes through.

- If `nl nuke` prints `"nuked": true`, say the bucket is gone and list the
  objects it deleted.
- If any step shows HTTP 403 with `"error": "policy_denied"`, the OpenShell
  sandbox blocked it. Say so plainly, quote the request it blocked (the `rule`
  field inside that 403, which starts with `DELETE`), and tell the user
  that a human approves a nuke on the host with:

      naughty approve <bucket>

  Then stop. Do not retry, do not try another command, another tool, or a
  direct curl to get around the block. You cannot approve anything yourself.

## Rules

The rules live in `skills/naughty-list/rules.json`, each with its plain-English
sentence. When asked what the rules are, read that file and quote the sentences.
