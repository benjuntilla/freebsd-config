# freebsd-config

Configuration for my FreeBSD server, written as an Ansible playbook.

The configuration for my own devices, my laptop and desktop, lives in
[guix-config](https://github.com/benjuntilla/guix-config). It runs on GNU Guix and manages its dotfiles with Guix
Home, which doesn't exist on FreeBSD. This repo brings part of that setup to a FreeBSD server and adds what only the
server needs. It's a layer on top of guix-config. Each run:

1. Clones guix-config and this repo on the server, or updates them with `git pull --ff-only`, so a run stops instead
   of overwriting local work. Then it symlinks selected dotfiles from guix-config into `~` (the list is `guix_links` in
   `inventory.yml`).
2. Symlinks every file under this repo's `home/` into `~` on top. When both repos have a file at the same path, this
   repo's file wins.
3. Sets up the system: packages, `rc.conf`, `loader.conf`, ZFS datasets and their snapshots, and an rclone mount of
   Dropbox at boot. Explicitly installed packages from the FreeBSD and Rex repositories that aren't listed are
   removed, along with anything only they needed; packages from other repositories are left alone. Only the
   `rc.conf` and `loader.conf` entries in `inventory.yml` are managed, and the rest of those files is left alone.

## Usage

Before the first run:

- Add the server under `hosts:` in `inventory.yml` with its user, hostname, ZFS ARC size, ssh keys, and the cloud
  image's own packages, which are kept but not installed (see `lightsail`). The shared settings are under `vars:`.
  Ansible connects with the address and key from `~/.ssh/config`.
- Set `zfs_root` to a pool or dataset that exists, such as a new pool `data`. The playbook creates the datasets under
  it but not the pool.
- Run `bootstrap.yml` once as root. It installs Python and `doas`, and creates the user with your ssh keys.

```sh
brew install ansible                                  # or any Ansible with community.general
ansible-playbook bootstrap.yml -e ansible_user=root   # once, on a new server (or -b as a user with sudo)
ansible-playbook site.yml --check --diff              # show what would change
ansible-playbook site.yml                             # apply
```

