# Common entry points. Fill in per-language commands.
.DEFAULT_GOAL := help

.PHONY: help smoke setup test lint fmt audit security secrets sbom mutation review dossie juiz gate gate-report review-pack hooks ci build deploy eval

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  %-10s %s\n", $$1, $$2}'

setup: ## Install dependencies / tooling
	./scripts/setup_gno_ci.sh
	./scripts/setup_gitleaks_ci.sh

test: ## Run the test suite
	python3 -B -m unittest discover -s tests
	OMP_NUM_THREADS=4 GOMAXPROCS=4 ./scripts/test.sh

lint: ## Run linters / type checks
	bash -n scripts/test.sh
	bash -n scripts/deploy_onyx.sh
	bash -n scripts/deploy_mainnet.sh
	bash -n scripts/setup_gno_ci.sh
	bash -n scripts/setup_gitleaks_ci.sh
	bash -ec 'source scripts/env.sh; gno fmt -diff realms/lotbook/*.gno'

fmt: ## Auto-format the code
	@echo "TODO: run formatter"

audit: ## No third-party packages: fail if a dependency manifest appears without an audit step
	@test -z "$$(git ls-files package.json requirements.txt pyproject.toml go.mod)" || { echo "dependency manifest found: add an audit step"; exit 1; }
	@echo "no third-party dependency manifests; realm imports only the Gno standard library"

# dist/PLACEHOLDER below makes upload-artifact/download-artifact round-trip in
# cd.yml work out of the box; delete it once build produces a real artifact.
build: ## Produce the release artifact in dist/
	@mkdir -p dist
	@echo "TODO: build artifact into dist/" | tee dist/PLACEHOLDER

deploy: ## Deploy to $(ENV) (ENV=staging|production)
	@echo "TODO: deploy to $(ENV)"

eval: ## Run the frozen LLM eval set; report pass rate + cost/task per class
	@echo "TODO: run eval against config/model-routing.yml (skip if no LLM calls)"

secrets: ## Scan the full git history for secrets (gitleaks)
	gitleaks detect --no-banner --redact $(if $(wildcard .gitleaks.toml),--config .gitleaks.toml,)

security: secrets audit ## SAST + dependency audit + secrets (N2+ must pass)
	semgrep scan --config p/security-audit --config p/owasp-top-ten --error --quiet .

sbom: ## Generate an SBOM into dist/sbom.json (needs syft)
	@mkdir -p dist
	syft dir:. -o cyclonedx-json=dist/sbom.json

mutation: ## Mutation testing of the Gno realm (N3, goal >=80% killed)
	python3 -B scripts/mutate_realm.py

smoke: ## End-to-end transactions on a throwaway local gnodev node (~4 min)
	python3 -B scripts/smoke_local.py

review: ## Cross-review: make review CONSTRUTOR=codex REVISOR=agy MARCO=m1 [FRIA=--fria]
	$${WORK_ROOT:-/home/davi/Work}/Brain/Tools/Revisao_Cruzada.sh --construtor $(CONSTRUTOR) --revisor $(REVISOR) $(FRIA) . $(MARCO)

dossie: ## Compliance triage heuristic -> docs/dossie_triagem.md
	python3 $${WORK_ROOT:-/home/davi/Work}/Brain/Tools/Dossie_Conformidade.py . --write docs/dossie_triagem.md

juiz: ## Replicate the official judge score (competitions)
	python3 $${WORK_ROOT:-/home/davi/Work}/Brain/Tools/Replica_Juiz.py --root .

gate: ## Quality gate for this project's level (runs make test/lint/security[/mutation])
	python3 scripts/gate_check.py --full --run

gate-report: ## Same as gate but never fails (audit older projects)
	python3 scripts/gate_check.py --full --report

review-pack: ## Print what a reviewer needs (see also: make review)
	@echo "Give the reviewer: repo (read-only), docs/spec.md, docs/risk-register.md, QUALIDADE.md. NOT the builder's reasoning."
	@echo "Use docs/reviews/TEMPLATE.md; reviewer must be a different model family."

hooks: ## Install git hooks (pre-commit + pre-push gate)
	pre-commit install --hook-type pre-commit --hook-type pre-push

ci: lint test security ## What CI runs
