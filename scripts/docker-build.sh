#!/bin/sh
# Build the ISO in a privileged Debian container (for machines that are not
# Debian 13). Only the output files are handed back to the calling user;
# the work tree (chroot/, cache/) must keep root ownership, because the
# base system is restored from cache/ on the next build.
#
# usage: scripts/docker-build.sh [--purge]
set -e

cd "$(dirname "$0")/.."
CLEAN="lb clean"
[ "$1" = "--purge" ] && CLEAN="lb clean --purge"

docker run --rm --privileged -v "$PWD":/work -w /work debian:trixie sh -c "
	set -e
	apt-get update -qq
	apt-get install -y -qq --no-install-recommends live-build debootstrap \
		squashfs-tools xorriso grub-efi-amd64-bin grub-pc-bin mtools \
		dosfstools syslinux syslinux-common isolinux ca-certificates zstd apt-utils >/dev/null
	$CLEAN
	lb config
	status=0
	lb build || status=\$?
	chown $(id -u):$(id -g) /work/*.iso /work/build.log 2>/dev/null || true
	exit \$status
"
