#!/bin/bash
# One-way export Hermes -> Obsidian vault (Shadow_work/ only). Silent on success.
P=/home/rizwa/.hermes/profiles/shadow
exec /home/rizwa/.local/bin/shadow-vault-export --db "$P/state.db" --knowledge "$P/knowledge" \
  --out "/mnt/c/Users/rizwa/Documents/ObsidianVault/Shadow_work" --exclude-file "$P/state/vault_export_exclude.txt" \
  --quiet --log "$P/logs/vault_export.log"
