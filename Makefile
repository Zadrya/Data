# SPDX-License-Identifier: GPL-3.0-or-later
#
# Local parity: the lint, test, licenses, authorship and commitlint jobs in CI
# call these targets. CodeQL, Scorecard and dependency review only run in CI.

SHELL := bash
.DEFAULT_GOAL := help

BASE ?= origin/main
COMMITLINT := npx --yes --package @commitlint/cli@21.2.4 -- commitlint

.PHONY: help setup check ci lint licenses test dataset-reproducible authorship commitlint commitlint-message commitlint-title

help: ## List the targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-20s %s\n", $$1, $$2}'

setup: ## Install the git hooks in this clone
	lefthook install

check: lint licenses test dataset-reproducible ## Fast checks, run before every commit

ci: check authorship commitlint ## Everything CI runs, run before opening a pull request

lint: ## Lint workflows, YAML, Markdown, shell scripts and Python
	actionlint
	zizmor --no-progress .github/workflows
	yamllint --strict .
	markdownlint-cli2 "**/*.md"
	shellcheck scripts/*.sh .lefthook/*/*.sh
	scripts/check-no-em-dash.sh
	uv run --locked black --check .
	uv run --locked mypy

licenses: ## Check that every file has license information (REUSE)
	reuse lint

test: ## Run the tests
	scripts/test-hooks.sh
	scripts/test-hooks-isolation.sh
	uv run --locked pytest

dataset-reproducible: ## Check that the committed dataset equals a fresh build from the committed inputs
	@tmp="$$(mktemp -d)"; trap 'rm -rf "$$tmp"' EXIT; \
	version="$$(uv run --locked python -c 'import json; print(json.load(open("dataset/substances.json", encoding="utf-8"))["datasetVersion"])')" \
	  || { echo "error: cannot read datasetVersion from dataset/substances.json" >&2; exit 1; }; \
	uv run --locked zadrya-data build --dataset-version "$$version" \
	  --base sources/base/Substances.json --snapshot sources/api --output "$$tmp/substances.json" >/dev/null \
	  || { echo "error: the committed inputs do not build" >&2; exit 1; }; \
	if cmp -s dataset/substances.json "$$tmp/substances.json"; then \
	  echo "dataset/substances.json is a fresh build of the committed inputs ($$version)"; \
	else \
	  echo "error: dataset/substances.json differs from a fresh build of the committed inputs;" \
	    "rebuild it with: uv run zadrya-data build --dataset-version $$version" >&2; \
	  exit 1; \
	fi

authorship: ## Check author, committer and attribution lines of BASE..HEAD
	scripts/check-authorship.sh $(BASE)..HEAD

commitlint: ## Check that the commits in BASE..HEAD are conventional
	$(COMMITLINT) --from $(BASE) --to HEAD --verbose

commitlint-message: ## Check one commit message file (FILE=path), used by the commit-msg hook
	$(COMMITLINT) --edit $(FILE)

commitlint-title: ## Check the pull request title in the PR_TITLE environment variable
	@[[ -n "$$PR_TITLE" ]] || { echo "error: PR_TITLE is empty" >&2; exit 1; }
	@printf '%s\n' "$$PR_TITLE" | $(COMMITLINT) --verbose
