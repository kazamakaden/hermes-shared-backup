#!/usr/bin/env bash
hostname
ls -la /root/.hermes/.env | awk '{print $5, $9}'
ls /root/.dsh/profiles 2>/dev/null | head -5
