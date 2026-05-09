#!/bin/bash
# Linux Service Installation for ConvertSafe
# Run this on your VPS/Linux server

set -e

echo "Installing ConvertSafe as SystemD Service..."

# Create user
sudo useradd -m -d /home/convertsafe convertsafe || true

# Create service file
sudo tee /etc/systemd/system/convertsafe.service > /dev/null <<EOF
[Unit]
Description=ConvertSafe File Converter Service
After=network.target

[Service]
Type=simple
User=convertsafe
WorkingDirectory=/home/convertsafe/convertsafe
ExecStart=/home/convertsafe/convertsafe/venv/bin/python convertsafe_production.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable convertsafe
sudo systemctl start convertsafe

echo "✓ Service installed and started!"
echo ""
echo "Commands:"
echo "  sudo systemctl status convertsafe    # Check status"
echo "  sudo systemctl stop convertsafe      # Stop service"
echo "  sudo systemctl restart convertsafe   # Restart"
echo "  journalctl -u convertsafe -f         # View logs"
