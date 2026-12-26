# 🐧 Linux Essentials and Disk Encryption Guide

## 🌐 Official Distribution Websites

| Distribution | Official website |
|---|---|
| Kali Linux | [kali.org](https://www.kali.org/) |
| Tails | [tails.net](https://tails.net/) |
| Debian | [debian.org](https://www.debian.org/) |
| Ubuntu | [ubuntu.com](https://ubuntu.com/) |
| Linux Mint | [linuxmint.com](https://linuxmint.com/) |
| Zorin OS | [zorin.com](https://zorin.com/) |

The basic disk commands in this guide are broadly the same across these distributions. Some tools, such as VeraCrypt, may need to be installed separately.

> ⚠️ **Example used throughout:** a new, empty data drive appears as `/dev/sdb`, and its first partition is `/dev/sdb1`. Device names vary between computers. Run the inspection commands below and confirm the target before proceeding. Partitioning, formatting, and encryption initialization can destroy data. Never run these steps on your system drive.

## 1. 🔎 Inspect Disks, CPU, and Mounted Filesystems

```bash
lsblk -o NAME,PATH,SIZE,TYPE,FSTYPE,MOUNTPOINTS,MODEL
# List disks and partitions, their paths, sizes, filesystems, mount points, and models

sudo fdisk -l
# Show disk partition tables

lscpu
# Show CPU model, architecture, cores, and threads

findmnt
# Show currently mounted filesystems and their mount points

df -hT
# Show filesystem types, total space, and available space for mounted filesystems
```

Check the `PATH`, `TYPE`, and `MOUNTPOINTS` columns before selecting a disk. A whole drive has type `disk`; a partition has type `part`.

## 2. 💽 Create a Partition and Filesystem

Use `fdisk` on the **whole drive**, not on a partition. This example uses the empty drive `/dev/sdb`:

```bash
sudo fdisk /dev/sdb
```

At the `fdisk` prompt, enter:

1. `n` — create a partition; accept the defaults to use the available space.
2. `p` — review the partition table.
3. `w` — write the changes and exit. Use `q` to quit without saving.

The first partition will usually be `/dev/sdb1`. Create an ext4 filesystem on it:

```bash
sudo mkfs.ext4 -L DATA /dev/sdb1  # Create an ext4 filesystem labeled DATA; erases existing data
sudo blkid /dev/sdb1              # Show the filesystem type and UUID
```

## 3. 📂 Mount, Check, and Unmount a Filesystem

Mounting makes the filesystem accessible at a directory called a mount point:

```bash
sudo mkdir -p /mnt/data            # Create the mount point
sudo mount /dev/sdb1 /mnt/data     # Mount the partition
df -hT /mnt/data                   # Check filesystem type and available space
sudo umount /mnt/data              # Unmount it; the command is spelled umount
```

If `umount` reports that the filesystem is busy, close programs using it and leave the mount directory before trying again. Do not run `mkfs` on a filesystem containing data you want to keep.

## 4. 🔐 Create and Use a VeraCrypt Container

A VeraCrypt container is an encrypted file that can be mounted and used like a filesystem. This example creates a 2 GiB container in your home directory:

```bash
mkdir -p ~/mnt/secure
veracrypt --text --create ~/secure-volume.hc \
  --size=2G --encryption=AES --hash=SHA-512 --filesystem=ext4
# Create the container; set its password when prompted

veracrypt --text ~/secure-volume.hc ~/mnt/secure  # Mount it and enter the password
veracrypt --text --list                           # List mounted VeraCrypt volumes
veracrypt --text --dismount ~/mnt/secure          # Dismount the container
```

## 5. 🛡️ Encrypt a Partition with LUKS / dm-crypt

`dm-crypt` provides Linux block-device encryption. LUKS is a common format managed by `cryptsetup`. The sequence is: initialize the partition, unlock it, create a filesystem inside it, then mount it. The example below **erases `/dev/sdb1`** during initialization.

```bash
sudo cryptsetup luksFormat /dev/sdb1
# Initialize LUKS; confirm the prompt and set a password

sudo cryptsetup open /dev/sdb1 data_crypt
# Unlock the partition as /dev/mapper/data_crypt

sudo mkfs.ext4 -L SECURE /dev/mapper/data_crypt
# Create the filesystem on first use only; do not repeat this on a volume with data

sudo mkdir -p /mnt/secure-data
sudo mount /dev/mapper/data_crypt /mnt/secure-data
# Mount the unlocked encrypted filesystem

df -hT /mnt/secure-data
# Check its filesystem type and available space

sudo umount /mnt/secure-data
sudo cryptsetup close data_crypt
# Unmount first, then close the encrypted mapping
```

View LUKS metadata and keyslot information (this does not reveal the password):

```bash
sudo cryptsetup luksDump /dev/sdb1
```
