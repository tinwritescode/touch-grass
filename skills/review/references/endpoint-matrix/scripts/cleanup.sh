#!/bin/zsh
# cleanup.sh <run-dir> [--keep-db]: stop the app, check stubs are reverted, drop the DB
# when every case passed. Writes <run-dir>/cleanup.txt for the report. Exit 1 if V2-STUB edits remain.
SKILL=${0:A:h:h}
RUN_DIR=${1:A}
source $RUN_DIR/run.env
# Homebrew libpq is keg-only: psqlq needs psql on PATH.
[[ -d /opt/homebrew/opt/libpq/bin ]] && path=(/opt/homebrew/opt/libpq/bin $path)
out=$RUN_DIR/cleanup.txt; : > $out

zsh $SKILL/scripts/boot.sh $RUN_DIR stop >/dev/null
[[ -f $RUN_DIR/jwks.pid ]] && kill $(<$RUN_DIR/jwks.pid) 2>/dev/null && rm -f $RUN_DIR/jwks.pid
echo "- App on port $PORT stopped." >> $out

stubs=$(git -C $WORKTREE grep -n 'V2-STUB' -- . 2>/dev/null)
if [[ -n $stubs ]]; then
  echo "- **V2-STUB edits still present:**" >> $out
  print -r -- "$stubs" | sed 's/^/  - `/; s/$/`/' >> $out
else
  echo "- No \`V2-STUB\` edits left in the worktree." >> $out
fi
now=$(git -C $WORKTREE status --short | awk '{print $2}' | paste -sd, -)
echo "- Worktree changes now: ${now:-none} (at setup: ${DIRTY_FILES:-none})." >> $out

bugging=$(awk -F'\t' '$6!="PASS"' $RUN_DIR/results.tsv 2>/dev/null | wc -l | tr -d ' ')
if [[ $2 != --keep-db && -s $RUN_DIR/results.tsv && $bugging == 0 ]]; then
  PGPASSWORD=$DB_PASSWORD psql -X -q -h $DB_HOST -p $DB_PORT -U $DB_USER -d postgres -c "DROP DATABASE IF EXISTS $DB_NAME" \
    && echo "- Run DB \`$DB_NAME\` dropped (PASS-only run)." >> $out
else
  echo "- Run DB \`$DB_NAME\` kept ($bugging BUGGING case(s) or --keep-db)." >> $out
fi
echo "- Shared containers left running; \`dist/\` (gitignored build output) left in place." >> $out
cat $out
[[ -z $stubs ]]
