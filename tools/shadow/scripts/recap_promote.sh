#!/bin/bash
# Applies a queued "save recap": exact backup + promote. Silent unless it acts.
exec /home/rizwa/.local/bin/shadow-recap-promote --knowledge /home/rizwa/.hermes/profiles/shadow/knowledge
