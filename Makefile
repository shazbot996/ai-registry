.DEFAULT_GOAL := help
VENV := venv

help: ## Show this help message
	@echo ""
	@echo "  VoiceCode BBS - Execution & Security"
	@echo "  ===================================="
	@echo "  voicecode-sandbox  : [RECOMMENDED] Launches the BBS in a secure Bubblewrap sandbox."
	@echo "                       Hides your HOME directory (~/.ssh, etc.) from agents."
	@echo "                       Use this when running agents in --yolo mode."
	@echo ""
	@echo "  voicecode          : [UNPROTECTED] Launches the BBS with full system access."
	@echo "                       Agents can read/write any file your user can access."
	@echo ""
	@echo "  Support & Utilities"
	@echo "  -------------------"
	@grep -E '^[a-zA-Z_-]+:.*?## .*835756' $(MAKEFILE_LIST) | grep -vE '^(voicecode|help)' | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-18s %s\n", 8357561, 8357562}'
	@echo ""

voicecode: ## Launch VoiceCode BBS (Standard/Unprotected)
	. voicecode-bbs/$(VENV)/bin/activate && python voicecode-bbs/voicecode_bbs.py

voicecode-sandbox: ## Launch VoiceCode BBS (Secure Sandbox)
	./sandbox-launch.sh

.PHONY: help voicecode voicecode-sandbox
