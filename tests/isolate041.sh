#!/bin/bash
# Disposable namespace account. No access to the user's home or session bus.
set -eu
cd "$(dirname "$0")/.."
out=$(mktemp -d)
echo "$out"
if [[ ${1:-} == --baseline041 ]]; then
    shift
    mkdir "$out/old"
    git archive f19f221 | tar -x -C "$out/old"
fi
mkdir "$out"/{home,run}
chmod 700 "$out/run"
grep -vE '^(liu|liu-test):' /etc/passwd > "$out/passwd"
echo 'liu-test:x:1041:1041:LIU Test:/tmp/tmp.liu-test:/bin/bash' >> "$out/passwd"
exec bwrap --unshare-user --uid 1041 --gid 1041 --unshare-pid --unshare-ipc --unshare-net \
 --die-with-parent --clearenv --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib \
 --symlink usr/lib64 /lib64 --symlink usr/sbin /sbin --ro-bind /etc /etc --ro-bind "$out/passwd" /etc/passwd \
 --ro-bind /sys /sys --dev /dev --proc /proc --tmpfs /tmp --tmpfs /run --tmpfs /var \
 --ro-bind /var/cache/fontconfig /var/cache/fontconfig --ro-bind "$PWD" /project \
 --bind "$out" /results --bind "$out/home" /tmp/tmp.liu-test --bind "$out/run" /run/session \
 --setenv HOME /tmp/tmp.liu-test --setenv USER liu-test --setenv LOGNAME liu-test \
 --setenv XDG_RUNTIME_DIR /run/session --setenv PATH /usr/bin:/bin --setenv LANG C.UTF-8 \
 --setenv LIBGL_ALWAYS_SOFTWARE 1 --setenv PYTHONDONTWRITEBYTECODE 1 --chdir /project "$@"
