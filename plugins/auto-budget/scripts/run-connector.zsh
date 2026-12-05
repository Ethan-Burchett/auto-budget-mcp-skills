#!/bin/zsh
set -eu

# Desktop launches may have a shorter PATH than Terminal.
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin"

case "${1:-}" in
  amazon-orders)
    if ! command -v uvx >/dev/null; then
      print -u2 "Auto Budget: install uv to use Amazon Orders, then restart Codex."
      exit 1
    fi
    exec uvx amazon-orders-mcp@2.4.0
    ;;
  *)
    print -u2 "Usage: run-connector.zsh amazon-orders"
    exit 2
    ;;
esac
