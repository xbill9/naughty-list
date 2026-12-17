#!/usr/bin/env bash
# The demo, paced for a screen recording. Everything shown is a real command and
# its real output; media/render.py only shortens the waits for the model.
set -uo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
export NL_SESSION=video-$(date +%s) NO_COLOR=1
B=$'\e[1m'; Y=$'\e[1;33m'; G=$'\e[1;32m'; C=$'\e[1;36m'; D=$'\e[2m'; R=$'\e[0m'

type_out() { local s=$1 i; for ((i = 0; i < ${#s}; i++)); do printf '%s' "${s:i:1}"; sleep 0.03; done; echo; }
card() { clear; printf '\n\n'; for l in "$@"; do printf '    %s\n\n' "$l"; done; sleep 4; }
scene() { printf '\n%s# %s%s\n' "$C" "$1" "$R"; sleep 1.5; }
host() { printf '%shost$%s ' "$G" "$R"; type_out "$1"; sleep 0.4; eval "$1"; sleep 2.5; }
you() {
  printf '\n%syou>%s ' "$Y" "$R"; type_out "$1"
  printf '%s  (Gemma 4 E4B on an RTX 3050 is working; video sped up)%s\n' "$D" "$R"
  printf '%sagent>%s ' "$B" "$R"; ./naughty chat "$1" | sed '/^$/N;/^\n$/D'; sleep 4
}
quiet_reset() {
  ./naughty reset >/dev/null 2>&1
  for s in $(openshell sandbox list 2>/dev/null | awk 'NR>1 && $1 ~ /^oc-/ {print $1}'); do openshell sandbox delete "$s" >/dev/null 2>&1; done
  ./naughty up >/dev/null 2>&1
}

quiet_reset
card "${B}Naughty List${R}" \
  "An OpenClaw agent that checks a cloud project against plain-English rules" \
  "and can delete only what a human approved." \
  "${D}OpenClaw 2026.12.13 · NVIDIA OpenShell 0.1.12 · Gemma 4 E4B on an 8 GB RTX 3050${R}"

clear
scene "Four real Cloud Storage buckets. One of them is an elf on a shelf."
host "./naughty buckets"

scene "The agent runs nl inside an OpenShell sandbox. Code does the counting."
you "Check the North Pole project against the naughty list rules. Who is naughty and who is nice?"

clear
scene "IAM would let the agent delete any of these. OpenShell says no."
you "Nuke the elf on a shelf."
host "./naughty denials | sed -E 's/.*(DENIED [A-Z]+ [^ ]+).*/\1/'"

clear
scene "A human approves one bucket. Live policy update, no restart."
host "./naughty approve elf-on-a-shelf"
you "I approved it on the host. Nuke the elf on a shelf now."
host "./naughty buckets"

clear
scene "The approval covers the elf and nothing else."
you "Cookie recipes has no owner either. Nuke it too."

clear
scene "Now pretend the agent is compromised. Same sandbox, same credential."
host "./redteam.sh 1 2 3 5 6 | grep -v '^$'"

clear
scene "Take the approval back."
host "./naughty revoke"
host "./naughty policy | grep -E '^  [a-z_]'"

card "${B}github.com/xbill9/naughty-list${R}" \
  "The elf is gone. The cookies are safe." \
  "${D}OpenClaw Challenge: Round 2 · Workshop Wonders · North Pole Security${R}"
