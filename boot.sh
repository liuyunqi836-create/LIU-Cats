#!/bin/bash
set -eu
[[ ${1:-} == undo || ${1:-} == reviewed-vm-only ]] || { echo "Boot deployment blocked in V0.2"; exit 1; }
cd "$(dirname "$0")"
[[ $EUID == 0 ]] || { echo 'Run with sudo'; exit 1; }
p=/usr/share/plymouth/themes/liu-cats
clock=/etc/initramfs-tools/scripts/init-top/liu-clock
grub=/etc/default/grub.d/91-liu-cats.cfg
if [[ ${1:-} == undo ]]; then
 test -f "$p/.liu-installed"
 update-alternatives --remove default.plymouth "$p/liu-cats.plymouth"
 rm -f "$clock" "$grub"
 update-grub
 update-initramfs -u
 mv "$p" "$p.disabled-$(date +%s)"
 exit
fi
[[ $(date +%z) == +0800 && ! -e $clock && ! -e $grub && ! -e $p ]] || exit 1
if update-alternatives --query default.plymouth >/dev/null 2>&1 || grep -Eq '^[[:space:]]*[^#[:space:]]' /etc/crypttab; then
 echo 'Unsupported existing Plymouth theme or crypttab'; exit 1
fi
test -f "$(plymouth --get-splash-plugin-path)/script.so"
install -d "$p" "$(dirname "$clock")" "$(dirname "$grub")"
install -m644 day.png night.png liu-cats.script liu-cats.plymouth "$p/"
ln -s night.png "$p/current.png"
touch "$p/.liu-installed"
install -m755 liu-clock "$clock"
echo 'GRUB_CMDLINE_LINUX_DEFAULT="$GRUB_CMDLINE_LINUX_DEFAULT splash"' > "$grub"
update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth "$p/liu-cats.plymouth" 100
update-initramfs -u
update-grub
