#!/bin/zsh
# run.sh <run-dir> [case-id...]: run the cases in <run-dir>/cases.zsh, write results.tsv.
# Verdict per case: PASS when every check passed and the case function returned 0.
setopt pipefail
SKILL=${0:A:h:h}
RUN_DIR=${1:A}; shift
[[ -f $RUN_DIR/run.env ]] || { print -u2 "no run.env in $RUN_DIR (run setup.sh first)"; exit 2; }
source $RUN_DIR/run.env
source $SKILL/scripts/lib.sh
[[ -f $SKILL/profiles/$PROFILE/helpers.sh ]] && source $SKILL/profiles/$PROFILE/helpers.sh
source $RUN_DIR/cases.zsh

(( ${+CASES} )) || { print -u2 "cases.zsh must set CASES=(...)"; exit 2; }

# Expected values freeze on the first run: a later run refuses a cases.zsh that edits or drops a locked check.
# Key per check, as written: case, label, op, expected. The actual expression stays fixable (a harness bug).
check_keys() {
  local line fn; local -a w
  while IFS= read -r line; do
    [[ $line =~ '^case_([A-Za-z0-9_]+)\(\)' ]] && fn=$match[1]
    w=(${(Z+C+)line})
    [[ $w[1] == check ]] && print -r -- "$fn"$'\t'"$w[2]"$'\t'"$w[4]"$'\t'"$w[5]"
  done < $RUN_DIR/cases.zsh
}
LOCK=$RUN_DIR/expected.lock
keys=$(check_keys | LC_ALL=C sort -u)
if [[ -f $LOCK ]]; then
  gone=$(LC_ALL=C comm -23 $LOCK <(print -r -- $keys))
  [[ -z $gone ]] || { print -u2 "cases.zsh edits or drops checks frozen in expected.lock (case, label, op, expected):"; print -u2 -r -- $gone; exit 2; }
fi
print -r -- $keys > $LOCK
# A subset run adds each case's NEEDS (cases.zsh: typeset -A NEEDS=(C5 C4)), kept in CASES order.
typeset -A want
add_case() { local c; for c in ${(s: :)NEEDS[$1]}; do add_case $c; done; want[$1]=1; }
if (( $# )); then for c in $@; do add_case $c; done; fi
local -a todo=()
for c in $CASES; do (( $# == 0 || ${+want[$c]} )) && todo+=($c); done
rm -rf $RUN_DIR/evidence $RUN_DIR/jars; mkdir -p $RUN_DIR/evidence $RUN_DIR/jars
: > $RUN_DIR/results.tsv; : > $RUN_DIR/checks.tsv; : > $RUN_DIR/seeds.tsv; : > $RUN_DIR/steps.tsv

clean() { print -r -- "${1//[$'\t\n']/ }"; }

for CASE_ID in $todo; do
  CASE_CHECKS=(); CASE_ENDPOINT='?'; CASE_TITLE='?'
  if ! typeset -f case_$CASE_ID >/dev/null; then
    print -u2 "missing function case_$CASE_ID"; exit 2
  fi
  case_$CASE_ID; rc=$?
  (( rc == 0 )) || CASE_CHECKS+=("0"$'\t'"case function"$'\t'"exit 0"$'\t'"exit $rc")
  (( ${#CASE_CHECKS} )) || CASE_CHECKS+=("0"$'\t'"checks"$'\t'"at least one check"$'\t'"none")
  st=PASS; exp=(); act=()
  for c in $CASE_CHECKS; do
    parts=("${(@ps:\t:)c}")
    [[ $parts[1] == 1 ]] || st=BUGGING
    exp+=("$parts[2]: $parts[3]"); act+=("$parts[2]: $parts[4]")
    print -r -- "$CASE_ID"$'\t'"$c" >> $RUN_DIR/checks.tsv
  done
  print -r -- "$CASE_ID"$'\t'"$(clean $CASE_ENDPOINT)"$'\t'"$(clean $CASE_TITLE)"$'\t'"$(clean "${(j:; :)exp}")"$'\t'"$(clean "${(j:; :)act}")"$'\t'"$st" >> $RUN_DIR/results.tsv
  print -r -- "$st $CASE_ID  $CASE_TITLE"
  [[ $st == PASS ]] || awk -F'\t' -v id=$CASE_ID '$1==id && $2==0 {print "    x " $3 ": expected " $4 ", got " $5}' $RUN_DIR/checks.tsv
done
rm -f $RUN_DIR/evidence/*.last-body
print -r -- "---"
awk -F'\t' '{n[$6]++} END {printf "PASS %d  BUGGING %d\n", n["PASS"]+0, n["BUGGING"]+0}' $RUN_DIR/results.tsv
