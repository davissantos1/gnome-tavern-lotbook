# Alterações feitas — Gnome Tavern / Lotbook

> Historical log. The 2026-12-11 update supersedes earlier participant-cap and test-count claims; see `docs/STATUS.md` for current evidence. The package remains local-only and undeployed.

- 24/11/2026: L3 implementada — leilão sealed-bid com commit-reveal, depósito fixo, SHA-256, reveal dentro da janela, slash para lances não revelados, reembolso via `Withdraw`, liquidação com desempate determinístico e renderização das fases no gnoweb. README documenta fórmula e fluxo. Suíte: 21/21 testes locais.
- 24/11/2026: parte local de L4 validada — gnodev carregou o pacote e gnoweb respondeu HTTP 200 no catálogo. Deploy Onyx aguarda ugnot via faucet manual.
- 24/11/2026: histórico de lances inglês adicionado à ficha (UTC, bidder, valor), com teste de ordem/conteúdo; commits sealed não expõem lances na fase commit. README convertido para inglês. Suíte: 22/22.
- 24/11/2026: validação final do gnoweb local após as mudanças: `/r/dev/lotbook` HTTP 200. `scripts/dev.sh` usa home sob `.tmp/gnodev-home` e filtra campo sensível do log do gnodev; encerrado após conferência.
- 24/11/2026: reforço adversarial do leilão inglês: `Bid` rejeita transferência que inclua denominações além de ugnot; créditos de reembolso passam por soma com checagem de overflow. Testes novos confirmam rejeição de transferência mista e aborto por overflow sem trocar o maior lance. Suíte: 24/24 com `OMP_NUM_THREADS=4`; `git diff --check` limpo. README atualizado. Nenhuma ação Onyx.
- 24/11/2026: L4 avançou sem transmissão — criado `scripts/deploy_onyx.sh` com consulta de saldo, corte conservador de 1.005.000 ugnot, confirmação manual e pacote preparado em `.tmp/` sob namespace do endereço. A RPC continuou sem saldo (`height: 0`, `data: ""`) e o script cancelou antes da assinatura/transmissão. `bash -n`, suíte 24/24 e `git diff --check` passaram.
- 24/11/2026: UX do catálogo identifica o tipo de leilão (`english`/`sealed-bid`) antes de abrir o lote; testes para ambos os formatos. Suíte: 25/25.
- 24/11/2026: Render Markdown endurecido contra quebra de linha maliciosa em título/descrição; CR/LF achatados e teste adversarial incluído. Suíte: 26/26.
- 24/11/2026: `CreateLot` rejeita duração que faria overflow no prazo final; teste cobre limite de `int64`. Suíte: 27/27.
- 24/11/2026: teste adversarial para empate no sealed-bid confirma vencedor pelo menor endereço lexicográfico e valida reembolso/pagamento do desempate. Suíte: 28/28.
- 24/11/2026: regressões sealed-bid cobrem commit após prazo, reveal inválido sem consumir a tentativa válida e settle repetido sem pagamento duplicado. Suíte local: 30/30; `git diff --check` limpo.
- 24/11/2026: ficha sealed-bid agora comunica corretamente o estado pós-commit: maior lance revelado ou ausência de reveals válidos. Regressão coberta na suíte 30/30; README atualizado.

- 24/11/2026: regressões do sealed-bid também cobrem auto-lance do vendedor e overflow nos prazos de commit e reveal; `OMP_NUM_THREADS=4 ./scripts/test.sh`: 31/31.
- 24/11/2026: capped sealed-bid participation at 64 commitments; the lot page discloses the cap, README explains the bounded settlement, and a regression verifies the next commit is rejected. `gno fmt`; `OMP_NUM_THREADS=4 GOMAXPROCS=4 ./scripts/test.sh`: 32/32; `git diff --check` clean.
- 24/11/2026: English auctions now cap bid history at 128 records because the full history is rendered on the lot page. The page and README disclose the cap; regression verifies the 129th bid aborts without changing the high bid. Suite: 33/33. The boundary test's reported gas is cumulative harness work across 128 calls, not an on-chain single-call estimate.
- 24/11/2026: sealed-bid lots now reject English-only `Settle` and `Cancel`; this prevents closing the reveal window early or trapping committed deposits. Regression checks both rejections preserve open status and escrow. The archived suite count was superseded by a 30/30 pre-fix rerun on 2026-11-25. See [verification evidence](docs/STATUS.md) for the current count.
