# Linux Essentials and Disk Encryption Guide

## Official Distribution Websites

| Distribution | Official website |
|---|---|
| Kali Linux | [kali.org](https://www.kali.org/) |
| Tails | [tails.net](https://tails.net/) |
| Debian | [debian.org](https://www.debian.org/) |
| Ubuntu | [ubuntu.com](https://ubuntu.com/) |
| Linux Mint | [linuxmint.com](https://linuxmint.com/) |
| Zorin OS | [zorin.com](https://zorin.com/) |

The disk commands below are broadly the same across these distributions.

> **Example scenario:** A new, empty data drive is detected as `/dev/sdb`, with its partition at `/dev/sdb1`. Confirm device names with `lsblk` first. If your target drive has a different name, replace the paths below with the actual ones. Partitioning, formatting, and initializing encryption can destroy data. Never run these commands on your system drive.

## 1. Inspect Disks, CPU, and Mounted Filesystems

```bash
lsblk -o NAME,PATH,SIZE,TYPE,FSTYPE,MOUNTPOINTS,MODEL
# Show disks, partitions, device paths, sizes, filesystems, mount points, and models

sudo fdisk -l
# Show partition tables

lscpu
# Show CPU model, architecture, cores, and threads

findmnt
# Show currently mounted filesystems

df -hT
# Show filesystem types, capacity, and available space for mounted filesystems
```

## 2. Partition a New Disk and Create a Filesystem

```bash
sudo fdisk /dev/sdb
```

In `fdisk`, enter `n` to create a partition, accept the defaults when prompted, enter `p` to review the layout, then enter `w` to write changes and exit. Enter `q` to quit without saving. The new partition will usually be `/dev/sdb1`.

```bash
sudo mkfs.ext4 -L DATA /dev/sdb1  # Create an ext4 filesystem labeled DATA; erases partition data
sudo blkid /dev/sdb1              # Show the filesystem UUID and type
```

## 3. Mount and Unmount

```bash
sudo mkdir -p /mnt/data
sudo mount /dev/sdb1 /mnt/data    # Mount the partition
df -hT /mnt/data                  # Show space usage for this mount point
sudo umount /mnt/data             # Unmount; the command is spelled umount
```

## 4. VeraCrypt Encrypted Container

```bash
mkdir -p ~/mnt/secure
veracrypt --text --create ~/secure-volume.hc \
  --size=2G --encryption=AES --hash=SHA-512 --filesystem=ext4
# Create a 2 GiB container; set the password when prompted

veracrypt --text ~/secure-volume.hc ~/mnt/secure  # Mount and enter the password
veracrypt --text --list                           # List mounted volumes
veracrypt --text --dismount ~/mnt/secure          # Dismount the container
```

## 5. LUKS / dm-crypt Encrypted Partition

`cryptsetup` manages LUKS encrypted volumes. After unlocking, the device appears under `/dev/mapper/`. The following commands erase `/dev/sdb1`:

```bash
sudo cryptsetup luksFormat /dev/sdb1
# Initialize encryption; confirm the prompt and set a password

sudo cryptsetup open /dev/sdb1 data_crypt
# Unlock as /dev/mapper/data_crypt

sudo mkfs.ext4 -L SECURE /dev/mapper/data_crypt
# Create a filesystem on first use only; do not repeat on a volume with data

sudo mkdir -p /mnt/secure-data
sudo mount /dev/mapper/data_crypt /mnt/secure-data
# Mount the unlocked volume

df -hT /mnt/secure-data
sudo umount /mnt/secure-data
sudo cryptsetup close data_crypt
# Unmount first, then close the encrypted mapping
```

Show LUKS information:

```bash
sudo cryptsetup luksDump /dev/sdb1
```
