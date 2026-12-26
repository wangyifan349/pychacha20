# Debian / Ubuntu Developer Environment Setup

For Debian and Ubuntu. The commands use packages from the distribution repositories and require `sudo` privileges.

## 1. Install development tools

```bash
sudo apt update
sudo apt install -y build-essential cmake pkg-config git curl wget ca-certificates
```

`build-essential` includes GCC, G++, Make, and other common build tools.

## 2. Install Go, Rust, and Python 3

```bash
sudo apt install -y golang-go rustc cargo python3 python3-pip
```

Check the installations:

```bash
gcc --version
g++ --version
cmake --version
go version
rustc --version
cargo --version
python3 --version
```

Install common Python libraries:

```bash
pip3 install --user requests numpy pandas matplotlib pillow pyyaml python-dotenv
```

Debian 12 / Ubuntu 23.04 and later may block system-level pip installs. If you see `externally-managed-environment`, use the distribution packages instead:

```bash
sudo apt install -y python3-requests python3-numpy python3-pandas python3-matplotlib python3-pil python3-yaml
```

## 3. Disable automatic updates, telemetry, and reports

Disable automatic APT package-list refreshes and unattended upgrades:

```bash
printf '%s\n' 'APT::Periodic::Update-Package-Lists "0";' 'APT::Periodic::Unattended-Upgrade "0";' | sudo tee /etc/apt/apt.conf.d/20auto-upgrades >/dev/null
sudo systemctl disable --now apt-daily.timer apt-daily-upgrade.timer
sudo systemctl mask apt-daily.timer apt-daily-upgrade.timer
sudo systemctl disable --now apt-daily.service apt-daily-upgrade.service unattended-upgrades.service
sudo systemctl mask apt-daily.service apt-daily-upgrade.service unattended-upgrades.service
```

On Ubuntu Desktop, disable the Software Center background service:

```bash
sudo systemctl disable --now packagekit.service
sudo systemctl mask packagekit.service
```

On Ubuntu, disable crash-reporting services and opt out of system reports if `ubuntu-report` is installed:

```bash
sudo systemctl disable --now apport.service whoopsie.service
ubuntu-report send no
```

On Debian/Ubuntu, if `popularity-contest` is installed, run this command and select the opt-out option:

```bash
sudo dpkg-reconfigure popularity-contest
```

Skip a command if its service or package is not installed. Check the update timers:

```bash
systemctl list-timers --all  # Confirm apt-daily timers are disabled
```

Manual `apt update` and `apt upgrade` still work. To unmask a unit, run `sudo systemctl unmask <unit-name>`.

## 4. Install OpenVPN and network tools

```bash
sudo apt install -y openvpn iproute2 iputils-ping dnsutils net-tools traceroute tcpdump
```

Common commands: `ip addr` shows interface addresses, `ip route` shows routes, `ping` checks connectivity, and `dig` queries DNS. Use the configuration and connection command provided by your VPN service.

## 5. Inspect and install kernels, drivers, and build dependencies

Show the running kernel, distribution information, and installed kernel packages:

```bash
uname -r
cat /etc/os-release
dpkg -l 'linux-image*' 'linux-headers*' | grep '^ii'
```

Refresh package metadata and check available kernel packages:

```bash
sudo apt update
apt-cache policy linux-image-amd64 linux-headers-amd64  # Debian
apt-cache policy linux-generic linux-headers-generic    # Ubuntu
```

Install the official Debian amd64 kernel and headers (the metapackages track repository updates):

```bash
sudo apt install -y linux-image-amd64 linux-headers-amd64
```

Install the Ubuntu generic kernel and headers:

```bash
sudo apt install -y linux-generic linux-headers-generic
```

Install DKMS and build tools for external kernel modules, such as some graphics and wireless drivers:

```bash
sudo apt install -y build-essential dkms
```

On Ubuntu, detect and install recommended proprietary drivers, commonly used for NVIDIA hardware:

```bash
sudo ubuntu-drivers devices
sudo ubuntu-drivers autoinstall
```

On Debian, inspect PCI devices and their bound drivers:

```bash
sudo lspci -nnk
```

On Debian 12 and later, if firmware is needed, make sure the APT sources include `non-free-firmware`, then run:

```bash
sudo apt update
sudo apt install -y firmware-linux firmware-linux-nonfree
```

## 6. Encrypted DNS (DNS-over-TLS)

Configure Cloudflare DNS-over-TLS on systems using `systemd-resolved`:

```bash
sudo apt install -y systemd-resolved
sudo mkdir -p /etc/systemd/resolved.conf.d
sudo tee /etc/systemd/resolved.conf.d/dns-over-tls.conf >/dev/null <<'EOF'
[Resolve]
DNS=1.1.1.1#cloudflare-dns.com 1.0.0.1#cloudflare-dns.com
FallbackDNS=2606:4700:4700::1111#cloudflare-dns.com 2606:4700:4700::1001#cloudflare-dns.com
DNSOverTLS=yes
EOF
sudo ln -sf /run/systemd/resolve/stub-resolv.conf /etc/resolv.conf
sudo systemctl enable --now systemd-resolved
sudo systemctl restart systemd-resolved
resolvectl status  # Show DNSOverTLS and the current DNS servers
resolvectl query example.com  # Test DNS resolution
```

## 7. GNOME night light and font scaling

Install GNOME Tweaks, enable the warmer night-light color, and increase interface text size:

```bash
sudo apt install -y gnome-tweaks
gsettings set org.gnome.settings-daemon.plugins.color night-light-enabled true
gsettings set org.gnome.settings-daemon.plugins.color night-light-temperature 4000
gsettings set org.gnome.desktop.interface text-scaling-factor 1.25
```

Adjust font family and size in **Tweaks → Fonts**. These settings apply to the GNOME desktop.
