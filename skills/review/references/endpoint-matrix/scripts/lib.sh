#!/bin/zsh
# Case DSL, sourced by run.sh. Needs RUN_DIR, BASE_URL, DB_* from run.env.
# Never name a variable `path`, `cdpath`, `fpath` or `manpath`: zsh ties them to $PATH etc.

typeset -ga CURL_HEADERS   # extra -H values for every req (profiles append)
typeset -ga CASE_CHECKS    # "ok<TAB>label<TAB>expected<TAB>actual" per check
typeset -g CASE_ID CASE_ENDPOINT CASE_TITLE CODE LOC BODY

mkdir -p $RUN_DIR/evidence $RUN_DIR/jars
# Homebrew libpq is keg-only: psqlq needs psql on PATH.
[[ -d /opt/homebrew/opt/libpq/bin ]] && path=(/opt/homebrew/opt/libpq/bin $path)

# proof <line...>: append lines to the current case's proof transcript, evidence/<ID>.txt.
proof() { [[ -n $CASE_ID ]] && print -rl -- "$@" >> $RUN_DIR/evidence/$CASE_ID.txt; return 0; }

# psqlq <sql>: query the run DB, print bare values. The query and its result go into the proof.
psqlq() {
  local out rc
  out=$(PGPASSWORD=$DB_PASSWORD psql -X -qAt -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -c "$1"); rc=$?
  if (( rc )); then proof "sql> $1" "=> psql FAILED (exit $rc)" ''
  else proof "sql> $1" "=> ${${out//$'\n'/ | }[1,300]:-(no rows)}" ''; fi
  [[ -n $out ]] && print -r -- $out
  return rc
}

# PKCE pair, fixed per run (43-char S256 challenge).
PKCE_VERIFIER=$(node -e 'console.log(require("crypto").randomBytes(48).toString("base64url"))')
PKCE_CHALLENGE=$(V=$PKCE_VERIFIER node -e 'console.log(require("crypto").createHash("sha256").update(process.env.V).digest("base64url"))')
(( ${#PKCE_CHALLENGE} == 43 )) || { print -u2 "lib.sh: bad PKCE challenge '$PKCE_CHALLENGE'"; exit 2; }

# meta <endpoint> <title>: first line of every case function.
meta() { CASE_ENDPOINT=$1; CASE_TITLE=$2; }

# jar <name>: cookie jar file of a browser owned by the current case.
# jar <CASE>/<name>: that case's browser, to continue it (replay, follow-up click).
jar() {
  if [[ $1 == */* ]]; then echo $RUN_DIR/jars/${1%%/*}-${1#*/}.jar
  else echo $RUN_DIR/jars/$CASE_ID-$1.jar; fi
}

# jar_drop <name> <cookie-prefix>: delete cookies (and their .sig) from a browser.
jar_drop() {
  local f=$(jar $1)
  [[ -f $f ]] || return 0
  awk -F'\t' -v p="$2" 'NF<7 || index($6, p) != 1' $f > $f.t && mv $f.t $f
}

# req <jar-name> <METHOD> <path|absolute-url> [curl args...] -> CODE, LOC, BODY
# Absolute URLs are reduced to their path and sent to BASE_URL.
# Each call is a row of steps.tsv (the report's case list). The local proof gets the curl command (secret header values masked), the cookie names the browser
# sent, the status, Location, Set-Cookie names and the first 600 body bytes.
req() {
  setopt localoptions extendedglob
  local jname=$1 method=$2 target=$3; shift 3
  local rpath=$(print -r -- $target | sed -E 's#^https?://[^/]+##')
  local jf=$(jar $jname) hdr=$(mktemp)
  touch $jf
  BODY=$RUN_DIR/evidence/$CASE_ID.last-body
  local -a hargs=() shown=()
  local h; for h in $CURL_HEADERS; do hargs+=(-H $h); done
  for h in $hargs "$@"; do
    [[ $h == (#i)(*key|*secret|*token|authorization|cookie):* ]] && h="${h%%:*}: ***"
    shown+=(${(q-)h})
  done
  local sent=$(awk -F'\t' 'NF>=7{print $6}' $jf | paste -sd, -)
  CODE=$(curl -sS -o $BODY -D $hdr -w '%{http_code}' -X $method -b $jf -c $jf $hargs "$@" "$BASE_URL$rpath")
  # Keep Secure cookies sendable over local http.
  awk -F'\t' -v OFS='\t' 'NF>=7{$4="FALSE"}1' $jf > $jf.t && mv $jf.t $jf
  LOC=$(grep -i '^location:' $hdr | head -1 | sed -E 's/^[Ll]ocation: *//; s/\r$//')
  local set=$(grep -i '^set-cookie:' $hdr | sed -E 's/^[^:]*: *([^=]*)=.*/\1/' | paste -sd, -)
  proof "\$ curl -X $method ${(q-):-$BASE_URL$rpath} $shown" \
    "  browser=$jname cookies sent: ${sent:-none}" \
    "<- $CODE at $(date +%H:%M:%S) location: ${LOC:-none} set-cookie: ${set:-none}" \
    "<- body ($(wc -c < $BODY | tr -d ' ') bytes): $(head -c 600 $BODY | tr '\n' ' ')" ''
  print -r -- "$CASE_ID"$'\t'"$jname"$'\t'"$method"$'\t'"${rpath[1,100]//$'\t'/ }"$'\t'"$CODE" >> $RUN_DIR/steps.tsv
  rm -f $hdr
}

# check <label> <actual> <op> <expected>; op: eq | ne | like (zsh glob) | set (non-empty) | unset (empty)
check() {
  local label=$1 actual=$2 op=$3 expected=${4:-} ok=0
  case $op in
    eq) [[ $actual == $expected ]] && ok=1 ;;
    ne) [[ $actual != $expected ]] && ok=1 ;;
    like) [[ $actual == ${~expected} ]] && ok=1 ;;
    set) [[ -n $actual ]] && ok=1; expected='(non-empty)' ;;
    unset) [[ -z $actual ]] && ok=1; expected='(empty)' ;;
    *) print -u2 "check: unknown op $op"; return 2 ;;
  esac
  [[ $op == ne ]] && expected="not $expected"
  CASE_CHECKS+=("$ok"$'\t'"$label"$'\t'"$expected"$'\t'"${actual//$'\t'/ }")
  proof "$( (( ok )) && echo '[PASS]' || echo '[FAIL]') check $label: expected ${expected//$'\n'/ }, got ${actual//$'\n'/ }" ''
  return 0
}

# record <key> <value>: test data id for the report (partner, user, client...).
record() { print -r -- "$CASE_ID"$'\t'"$1"$'\t'"$2" >> $RUN_DIR/seeds.tsv; }
