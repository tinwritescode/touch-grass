#!/bin/zsh
# setup.sh --worktree <path> --profile <name> --scratch <dir> [--base origin/staging] [--port 3291] [--set KEY=VALUE ...]
# Creates a run dir, infra, a fresh DB, v2.env (--set wins over the profile); builds and boots the app.
# First and last line: RUN_DIR=<path>, so a background run names its dir at once. Re-boot after a stub edit with: boot.sh <run-dir>
setopt err_return pipefail
SKILL=${0:A:h:h}
zparseopts -D -E -A o -worktree: -profile: -scratch: -base: -port: -set+:=user_sets
WORKTREE=${o[--worktree]:A}; PROFILE=${o[--profile]}; SCRATCH=${o[--scratch]:A}
BASE_REF=${o[--base]:-origin/staging}; PORT=${o[--port]:-3291}
[[ -d $WORKTREE && -n $PROFILE && -d $SCRATCH ]] || { print -u2 "usage: setup.sh --worktree W --profile P --scratch S"; exit 2; }
P=$SKILL/profiles/$PROFILE
[[ -f $P/profile.sh && -f $P/env.json ]] || { print -u2 "no profile at $P"; exit 2; }
source $P/profile.sh

while lsof -ti tcp:$PORT >/dev/null 2>&1; do PORT=$((PORT + 1)); done
BRANCH=$(git -C $WORKTREE rev-parse --abbrev-ref HEAD)
SLUG=${${BRANCH:l}//[^a-z0-9]/_}
STAMP=$(date +%Y%m%d%H%M%S)
RUN_DIR=$SCRATCH/v2-run-$SLUG-$STAMP
DB_NAME=v2_${SLUG[1,40]}_$STAMP
mkdir -p $RUN_DIR
echo "RUN_DIR=$RUN_DIR"

echo "infra..."
extra=("${(@f)$(profile_infra)}")
PGPASSWORD=$DB_PASSWORD psql -X -q -h $DB_HOST -p $DB_PORT -U $DB_USER -d postgres -c "CREATE DATABASE $DB_NAME"

cat > $RUN_DIR/run.env <<EOF
PROFILE=$PROFILE
WORKTREE=$WORKTREE
SCRATCH=$SCRATCH
BRANCH=$BRANCH
BASE_REF=$BASE_REF
HEAD_SHA=$(git -C $WORKTREE rev-parse HEAD)
DIRTY_FILES="$(git -C $WORKTREE status --short | awk '{print $2}' | paste -sd, -)"
STARTED="$(date '+%Y-%m-%d %H:%M')"
PORT=$PORT
BASE_URL=http://localhost:$PORT
READY_PATH=$READY_PATH
APP_ENTRY=$APP_ENTRY
APP_DEBUG=$APP_DEBUG
DB_HOST=$DB_HOST
DB_PORT=$DB_PORT
DB_USER=$DB_USER
DB_PASSWORD=$DB_PASSWORD
DB_NAME=$DB_NAME
REDIS_CONTAINER=$REDIS_CONTAINER
EOF

sets=(--set PORT=$PORT --set DB_NAME=$DB_NAME)
for kv in $extra; do [[ $kv == *=* ]] && sets+=(--set $kv); done
sets+=($user_sets)
node $SKILL/scripts/gen-env.mjs --example $WORKTREE/.env.example --profile $P/env.json --out $RUN_DIR/v2.env $sets
# Optional profile hook for side services that need the generated env (e.g. a JWKS server).
(( $+functions[profile_post_env] )) && profile_post_env $RUN_DIR

echo "build..."
if ! (cd $WORKTREE && eval $BUILD_CMD) > $RUN_DIR/build.log 2>&1; then
  echo "BUILD FAILED $RUN_DIR/build.log"; tail -20 $RUN_DIR/build.log; echo "RUN_DIR=$RUN_DIR"; exit 1
fi
zsh $SKILL/scripts/boot.sh $RUN_DIR || { echo "RUN_DIR=$RUN_DIR"; exit 1; }
echo "RUN_DIR=$RUN_DIR"
