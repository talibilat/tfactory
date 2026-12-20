.PHONY: install check

install:
	python3 scripts/install.py

check:
	python3 -B scripts/design_skills.py --installed
	python3 -B scripts/tests/test_design_install.py
	tools/design/node_modules/.bin/playwright-cli --version
	.venv/bin/crapper --help > /dev/null
	.venv/bin/mutator --help > /dev/null
	tools/harden --help > /dev/null
	tools/lane/lane compose --help > /dev/null
	@for d in skills/*/; do name=$$(basename $$d); test -e "$$HOME/.agents/skills/$$name" || { echo "missing skill link: $$name"; exit 1; }; test -e "$$HOME/.gemini/config/skills/$$name" || { echo "missing Gemini skill link: $$name"; exit 1; }; done
	python3 -B tools/tests/test_flow.py
	python3 -B tools/tests/test_progress.py
	python3 -B tools/tests/test_proof_meaningful.py
	@echo "check: OK"
