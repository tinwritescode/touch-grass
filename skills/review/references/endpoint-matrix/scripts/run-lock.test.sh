#!/bin/zsh
# run-lock.test.sh: run.sh freezes each check's expected value on the first run.
# Run: zsh run-lock.test.sh  (no app, DB or profile needed)
D=$(mktemp -d); trap 'rm -rf $D' EXIT
RUN=${0:A:h}/run.sh
print 'PROFILE=none' > $D/run.env
cases() { print -r -- "CASES=(C1)
case_C1() {
  meta 'GET /x' 't'
  check status $1 eq 303   # comment
  check 'Row count' \"\$(print 1)\" eq 1
}" > $D/cases.zsh; }
fail() { print -u2 "FAIL: $1"; exit 1; }

cases 303
zsh $RUN $D >/dev/null || fail 'first run should pass and write the lock'
grep -q $'C1\tstatus\teq\t303' $D/expected.lock || fail 'lock lacks status check'

cases 200    # actual expression edited: allowed
zsh $RUN $D >/dev/null 2>&1; (( $? != 2 )) || fail 'editing the actual expression was refused'

sed -i '' 's/eq 1$/eq 2/' $D/cases.zsh    # expected edited: refused
zsh $RUN $D >/dev/null 2>&1; (( $? == 2 )) || fail 'editing an expected value was not refused'

cases 303; sed -i '' '/Row count/d' $D/cases.zsh    # check dropped: refused
zsh $RUN $D >/dev/null 2>&1; (( $? == 2 )) || fail 'dropping a check was not refused'
print 'ok'
