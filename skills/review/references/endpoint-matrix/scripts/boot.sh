#!/bin/zsh
# boot.sh <run-dir> [stop]: (re)start the app from <worktree>/dist with <run-dir>/v2.env.
# Prints `UP <log>` or `DIED <log>` plus the first error block. Each boot gets its own log.
RUN_DIR=${1:A}
source $RUN_DIR/run.env

stop_app() {
  [[ -f $RUN_DIR/app.pid ]] || return 0
  local pid=$(<$RUN_DIR/app.pid)
  if kill $pid 2>/dev/null; then
    for i in {1..40}; do kill -0 $pid 2>/dev/null || break; sleep 0.25; done
    kill -9 $pid 2>/dev/null
  fi
  rm -f $RUN_DIR/app.pid
}

stop_app
[[ $2 == stop ]] && { echo STOPPED; exit 0; }

if lsof -ti tcp:$PORT >/dev/null 2>&1; then
  echo "DIED port $PORT is taken by pid $(lsof -ti tcp:$PORT | head -1), not by this run"; exit 1
fi

mkdir -p $RUN_DIR/logs
n=$(( $(ls $RUN_DIR/logs | wc -l) + 1 ))
LOG=$RUN_DIR/logs/boot-$n.log
cd $WORKTREE
DEBUG=$APP_DEBUG node --env-file=$RUN_DIR/v2.env $APP_ENTRY > $LOG 2>&1 &
echo $! > $RUN_DIR/app.pid

for i in {1..80}; do
  if [[ $(curl -s -o /dev/null -w '%{http_code}' $BASE_URL$READY_PATH) == 2* ]]; then
    echo "UP $LOG"; exit 0
  fi
  if ! kill -0 $(<$RUN_DIR/app.pid) 2>/dev/null; then
    echo "DIED $LOG"
    sed -E 's/\x1b\[[0-9;]*m//g' $LOG | grep -a -m1 -B1 -A5 -E 'ERROR|Error:|Exception|throw ' | cut -c1-240
    rm -f $RUN_DIR/app.pid; exit 1
  fi
  sleep 1
done
echo "TIMEOUT $LOG"; tail -5 $LOG | cut -c1-240; exit 1
