# freebsd-config

Configuration for my FreeBSD server, written as an Ansible playbook.

The configuration for my own devices, my laptop and desktop, lives in
[guix-config](https://github.com/benjuntilla/guix-config). It runs on GNU Guix and manages its dotfiles with Guix
Home, which doesn't exist on FreeBSD. This repo brings part of that setup to a FreeBSD server and adds what only the
server needs. It's a layer on top of guix-config. Each run:

1. Clones guix-config and this repo on the server, or updates them with `git pull --ff-only`, so a run stops instead
   of overwriting local work. Then it symlinks selected dotfiles from guix-config into `~` (the list is `guix_links` in
   `vars.yml`).
2. Symlinks every file under this repo's `home/` into `~` on top. When both repos have a file at the same path, this
   repo's file wins.
3. Sets up the system: packages, `rc.conf`, `loader.conf`, ZFS datasets and their snapshots, and an rclone mount of
   Dropbox at boot. Explicitly installed packages from the FreeBSD and Rex repositories that aren't listed are
   removed, along with anything only they needed; packages from other repositories are left alone. Only the
   `rc.conf` and `loader.conf` entries in `vars.yml` are managed, and the rest of those files is left alone.

## Usage

Before the first run:

- Add the server to `inventory.ini` and give it a `host_vars/<host>.yml` with its user, hostname, ZFS ARC size, ssh
  keys, and the cloud image's own packages (see `host_vars/lightsail.yml`). Ansible connects with the address and key
  from `~/.ssh/config`.
- Create the ZFS pool `data`. The playbook manages its datasets but doesn't create the pool.
- Run `bootstrap.yml` once as root. It installs Python and `doas`, and creates the user with your ssh keys.

```sh
brew install ansible                                  # or any Ansible with community.general
ansible-playbook bootstrap.yml -e ansible_user=root   # once, on a new server
ansible-playbook site.yml --check --diff              # show what would change
ansible-playbook site.yml                             # apply
```

