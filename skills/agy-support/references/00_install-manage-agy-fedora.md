# Install & Update Antigravity Hub and IDE on Fedora KDE

> **Baseline snapshot** (verified on Fedora KDE 44, Antigravity v1.107.0; reviewed 2026-12-07). Verify live OS version, downloaded archive filenames, and target paths before running commands. Windows 11 install, update, and launcher steps are not yet documented here.

## 1. Initial Installation

1. Download **Antigravity** and **Antigravity IDE** from [Antigravity Google](https://antigravity.google/download). Confirm the exact tarball names in `~/Downloads` (adjust filenames below if release/arch suffixes differ).

2. Create install directories in `/opt/` and extract both archives:
```bash
sudo mkdir -p /opt/antigravity /opt/antigravity-ide

sudo tar -xzf ~/Downloads/Antigravity.tar.gz -C /opt/antigravity --strip-components=1
sudo tar -xzf ~/Downloads/'Antigravity IDE.tar.gz' -C /opt/antigravity-ide --strip-components=1
```

3. Create global symlinks:
```bash
sudo ln -sf /opt/antigravity/antigravity /usr/local/bin/antigravity
sudo ln -sf /opt/antigravity-ide/bin/antigravity-ide /usr/local/bin/antigravity-ide
sudo ln -sf /opt/antigravity-ide/bin/antigravity-ide /usr/local/bin/agy-ide
```

4. Verify installation (should return version, symlink paths, and resolved `/opt/` targets):
```bash
antigravity-ide --version && which antigravity antigravity-ide agy-ide && readlink -f /usr/local/bin/antigravity /usr/local/bin/antigravity-ide
```

5. Create separate `.desktop` launcher entries:
```bash
IDE_ICON=$(find /opt/antigravity-ide -name "code.png" -o -name "*antigravity*.png" | head -n 1)

cat << 'EOF' | sudo tee /usr/share/applications/antigravity.desktop > /dev/null
[Desktop Entry]
Name=Antigravity
Comment=Google Antigravity Agent Hub
Exec=/usr/local/bin/antigravity --ozone-platform-hint=auto %U
Icon=applications-development
Type=Application
StartupNotify=true
StartupWMClass=Antigravity
Categories=Development;IDE;
EOF

cat << EOF | sudo tee /usr/share/applications/antigravity-ide.desktop > /dev/null
[Desktop Entry]
Name=Antigravity IDE
Comment=Agentic Code Editor powered by Gemini
Exec=/usr/local/bin/antigravity-ide --ozone-platform-hint=auto %F
Icon=${IDE_ICON:-applications-development}
Type=Application
StartupNotify=true
StartupWMClass=Antigravity IDE
Categories=Development;IDE;
MimeType=text/plain;inode/directory;
EOF

sudo update-desktop-database /usr/share/applications
```

6. Clean up downloaded tarballs after verifying launch:
```bash
rm -f ~/Downloads/Antigravity.tar.gz ~/Downloads/'Antigravity IDE.tar.gz'
```

## 2. Manage Update

1. Locate your local or verified update script (`<path-to-update-script>`). If fetching from a remote source, use a raw URL pinned to a specific commit or verify its SHA-256 checksum—never blindly execute an unpinned branch head.
2. Inspect the script before running to confirm target paths, `sudo` scope, and rollback/backup behavior:
```bash
less <path-to-update-script>
```
3. Quit running Antigravity Hub and IDE instances, then make the script executable and run it:
```bash
chmod +x <path-to-update-script>
<path-to-update-script>
```
4. Verify the updated build and symlinks:
```bash
antigravity-ide --version && which antigravity antigravity-ide agy-ide
```
