# Alterações feitas — Gnome Tavern / Lotbook

- 24/11/2026: L3 implementada — leilão sealed-bid com commit-reveal, depósito fixo, SHA-256, reveal dentro da janela, slash para lances não revelados, reembolso via `Withdraw`, liquidação com desempate determinístico e renderização das fases no gnoweb. README documenta fórmula e fluxo. Suíte: 21/21 testes locais.
- 24/11/2026: parte local de L4 validada — gnodev carregou o pacote e gnoweb respondeu HTTP 200 no catálogo. Deploy Onyx aguarda ugnot via faucet manual.
- 24/11/2026: histórico de lances inglês adicionado à ficha (UTC, bidder, valor), com teste de ordem/conteúdo; commits sealed não expõem lances na fase commit. README convertido para inglês. Suíte: 22/22.
- 24/11/2026: validação final do gnoweb local após as mudanças: `/r/dev/lotbook` HTTP 200. `scripts/dev.sh` usa home sob `.tmp/gnodev-home` e filtra campo sensível do log do gnodev; encerrado após conferência.
- 24/11/2026: reforço adversarial do leilão inglês: `Bid` rejeita transferência que inclua denominações além de ugnot; créditos de reembolso passam por soma com checagem de overflow. Testes novos confirmam rejeição de transferência mista e aborto por overflow sem trocar o maior lance. Suíte: 24/24 com `OMP_NUM_THREADS=4`; `git diff --check` limpo. README atualizado. Nenhuma ação Onyx.
