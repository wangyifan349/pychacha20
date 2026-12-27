# Tor obfs4 Bridge Setup (Debian / Ubuntu)

This guide configures an obfs4 bridge, not an exit relay. Use a Debian or Ubuntu release currently supported by the Tor Project repository and a public server whose TCP ports can be reached from the internet.

## 1. Add the Tor Project repository

Check the distribution, release codename, and architecture. The codename is used below, so the source entry follows the installed Debian or Ubuntu release instead of a hard-coded older release:

```bash
cat /etc/os-release
uname -m
dpkg --print-architecture
```

Install repository tools and add the Tor signing key:

```bash
sudo apt update
sudo apt install -y apt-transport-https gpg wget
wget -qO- https://deb.torproject.org/torproject.org/A3C4F0F979CAA22CDBA8F512EE8CBC9E886DDD89.asc | gpg --dearmor | sudo tee /usr/share/keyrings/deb.torproject.org-keyring.gpg >/dev/null
```

Write the repository entry using the system's detected codename:

```bash
sudo sh -c '. /etc/os-release
cat > /etc/apt/sources.list.d/tor.list <<EOF
deb [signed-by=/usr/share/keyrings/deb.torproject.org-keyring.gpg] https://deb.torproject.org/torproject.org ${VERSION_CODENAME} main
deb-src [signed-by=/usr/share/keyrings/deb.torproject.org-keyring.gpg] https://deb.torproject.org/torproject.org ${VERSION_CODENAME} main
EOF'
```

Install Tor and obfs4:

```bash
sudo apt update
sudo apt install -y tor deb.torproject.org-keyring obfs4proxy
```

The Tor Project repository publishes packages for supported Debian and Ubuntu releases. If `apt update` reports that the detected codename has no Release file, that release is not available in the Tor repository yet; use the distribution's Tor packages or a supported release. Debian 10 (`buster`) and Debian 11 (`bullseye`) are obsolete and should not be configured as current suites.

## 2. Configure the bridge

Choose two different externally reachable TCP ports. The example uses `9999` for Tor and `8888` for obfs4. Replace the contact address and nickname with your own; the contact address is published.

Back up the existing configuration, then write the bridge configuration:

```bash
sudo cp -a /etc/tor/torrc /etc/tor/torrc.bak
sudo tee /etc/tor/torrc >/dev/null <<'EOF'
Log notice file /var/log/tor/log
ORPort 9999 IPv4Only
ExtORPort auto
BridgeRelay 1
PublishServerDescriptor bridge
ExitPolicy reject *:*
ServerTransportPlugin obfs4 exec /usr/bin/obfs4proxy
ServerTransportListenAddr obfs4 0.0.0.0:8888
ContactInfo you@example.org
Nickname ChooseNameHere
AccountingMax 1000 GB
ControlPort 127.0.0.1:9051
CookieAuthentication 1
EOF
```

For the bridge profile, allow TCP ports `9999` and `8888` through the host firewall and any router/NAT. For UFW, if it is enabled:

```bash
sudo ufw allow 9999/tcp
sudo ufw allow 8888/tcp
```

### Restricted exit relay (alternative to the bridge)

Do not combine this with `BridgeRelay 1` or the obfs4 bridge settings above. Replace `/etc/tor/torrc` with this profile to run a limited exit relay. Tor can also use it as a middle relay; an exit relay is not a Guard/entry relay. For a Guard/middle relay, keep `ExitRelay 0` and `ExitPolicy reject *:*` instead.

```bash
sudo cp -a /etc/tor/torrc /etc/tor/torrc.bak
sudo tee /etc/tor/torrc >/dev/null <<'EOF'
Log notice file /var/log/tor/log
ORPort 9999 IPv4Only
ExitRelay 1
ExitPolicy accept *:80
ExitPolicy accept *:443
ExitPolicy accept *:8080
ExitPolicy accept *:53
ExitPolicy accept *:853
ExitPolicy reject *:*
AccountingMax 5000 GB
ContactInfo you@example.org
Nickname ChooseNameHere
SocksPort 0
ControlPort 127.0.0.1:9051
CookieAuthentication 1
EOF
```

The final `ExitPolicy reject *:*` blocks every other destination port, including 22, 25, 445, and 3389. Ports 53 and 853 allow TCP only; Tor does not carry UDP exit traffic. Open inbound TCP `9999` for this profile (not obfs4 port `8888`).

## 3. Start and check Tor

```bash
sudo systemctl enable --now tor@default
sudo systemctl restart tor@default
sudo systemctl status tor@default --no-pager
sudo journalctl -u tor@default -n 50 --no-pager
```

Check the service status and logs above for successful bootstrap and port reachability. Tor's external reachability self-test can take several minutes.

## 4. Read the bridge line and fingerprint

Share the bridge line only with people who need to connect to your bridge:

```bash
sudo cat /var/lib/tor/pt_state/obfs4_bridgeline.txt
sudo cat /var/lib/tor/fingerprint
```

The obfs4 bridge line contains the actual public address, obfs4 port, fingerprint, and certificate. Do not replace its certificate with the fingerprint file contents.
