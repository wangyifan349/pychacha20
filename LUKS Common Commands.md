# Common LUKS Commands

Replace `/dev/sdXn` with the target partition (for example, `/dev/sdb1`) and `mydata` with the mapping name.

## 🔎 Inspect devices and LUKS headers

```bash
lsblk -f
sudo cryptsetup luksDump /dev/sdXn
```

## 🔐 Create, unlock, and close a mapping

```bash
sudo cryptsetup luksFormat /dev/sdXn   # Initialize a LUKS container; existing data becomes inaccessible
sudo cryptsetup open /dev/sdXn mydata  # Unlock and create /dev/mapper/mydata
sudo cryptsetup status mydata          # Show mapping status
sudo cryptsetup close mydata           # Close the mapping; unmount it first if mounted
```

## 💾 Create a filesystem and mount it

```bash
sudo mkfs.ext4 /dev/mapper/mydata
sudo mkdir -p /mnt/mydata
sudo mount /dev/mapper/mydata /mnt/mydata
```

`mkfs.ext4` creates an ext4 filesystem on the unlocked mapping. Running it on an existing filesystem erases its data.

When finished:

```bash
sudo umount /mnt/mydata
sudo cryptsetup close mydata
```

## 🔑 Manage passphrases and keyslots

```bash
sudo cryptsetup luksAddKey /dev/sdXn     # Add a passphrase/key; prompts for an existing credential and the new one
sudo cryptsetup luksChangeKey /dev/sdXn  # Change a passphrase; prompts for the old and new passphrases
sudo cryptsetup luksDump /dev/sdXn       # Show keyslot status
sudo cryptsetup luksKillSlot /dev/sdXn 1 # Remove a keyslot; replace 1 with its slot number
```

Removing a keyslot invalidates its credential. Keep at least one usable credential.
