#!/usr/bin/env bash
echo "host=$(hostname)"; id -un; ls -d /root/.hermes/profiles/* 2>/dev/null | head -5
