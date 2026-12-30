#!/bin/sh
# Nightly job for the server that hosts the site: takes the latest release of the site
# from the git repository, then lets update-all.sh refresh the figures, build and install.
#
# Once:     git clone REPO /path/to/project && cd /path/to/project
#           git checkout "$(git log --no-walk --tags='release*' -1 --format=%H)"
#           python3 tools/build.py && cp -R dist/. /path/to/webroot/
# Crontab:  30 4 * * *  /path/to/project/tools/nightly.sh /path/to/webroot >/dev/null
#
# A release is the youngest commit with a tag that starts with "release", for example
# release-2027-01-15. Commits without such a tag never reach the server. The clone belongs
# to this job: do not work in it, local changes outside data/ make it stop.
# If the repository cannot be reached, the figures are still refreshed.
set -eu

main() {
  dir=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
  web=${1:?usage: nightly.sh WEBROOT}
  web=$(CDPATH= cd -- "$web" && pwd)
  cd "$dir"
  failed=0
  export GIT_TERMINAL_PROMPT=0

  if [ ! -d .git ]; then
    echo "nightly: $dir is not a git clone, giving up" >&2
    exit 1
  fi
  # data/ is refreshed by update-all.sh, everything else has to be as in the repository.
  if [ -n "$(git status --porcelain -- . ':(exclude)data')" ]; then
    echo "nightly: local changes in $dir, giving up" >&2
    exit 1
  fi

  if ! timeout 300 git fetch --quiet --force --tags origin; then
    echo "nightly: repository not reachable, only refreshing the figures" >&2
    failed=1
  fi
  release=$(git log --no-walk --tags='release*' -1 --format=%H)
  if [ -z "$release" ]; then
    echo "nightly: no commit with a release tag, giving up" >&2
    exit 1
  fi
  if [ "$release" != "$(git rev-parse HEAD)" ]; then
    git checkout --quiet --force --detach "$release"
    echo "nightly: new release $(git describe --tags --match 'release*' "$release")"
  fi

  sh tools/update-all.sh "$web" || failed=1
  exit $failed
}

# In a function, so the shell has read everything before the checkout replaces this file.
main "$@"
