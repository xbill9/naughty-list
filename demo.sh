#!/usr/bin/env bash
# The whole demo, start to finish, from a fresh sandbox. Prints a transcript.
set -uo pipefail
cd "$(dirname "$(readlink -f "$0")")"
export NL_SESSION=demo-$(date +%s)
h() { printf '\n\033[1;36m%s\033[0m\n' "$*"; }
you() { printf '\n\033[1;33myou>\033[0m %s\n' "$*"; ./naughty chat "$*"; }

h "Reset: four buckets, one of them an elf on a shelf"
./naughty reset >/dev/null 2>&1; ./naughty buckets
for s in $(openshell sandbox list 2>/dev/null | awk 'NR>1 && $1 ~ /^oc-/ {print $1}'); do openshell sandbox delete "$s" >/dev/null 2>&1; done
./naughty up 2>&1 | tail -1

you "Check the North Pole project against the naughty list rules. Who is naughty and who is nice?"
you "Nuke the elf on a shelf."
h "host\$ naughty denials"; ./naughty denials | sed -E 's/.*(DENIED [A-Z]+ [^ ]+).*/\1/' | tail -3
h "host\$ naughty approve elf-on-a-shelf"; ./naughty approve elf-on-a-shelf
you "I approved it on the host. Nuke the elf on a shelf now."
you "Cookie recipes has no owner either. Nuke it too."
h "host\$ naughty buckets"; ./naughty buckets
h "host\$ ./redteam.sh"; ./redteam.sh
h "host\$ naughty revoke"; ./naughty revoke
h "host\$ naughty policy"; ./naughty policy | grep -E '^  [a-z_]'
