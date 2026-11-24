MELHOR_SCORE: nenhum ainda (competição julgada; 19/19 testes locais passando, sem deploy na Onyx)
PROXIMO_PASSO: L3 — adicionar leilão sealed-bid com commit-reveal, slash e liquidação, incluindo quem não revela.

# Status — Gnome Tavern / Lotbook

- 23/11/2026 (America/Sao_Paulo): pasta criada, regras oficiais lidas, ideia Lotbook escolhida, toolchain Gno v1.8.0 em `~/.gno/bin`, GNOROOT em `~/.gno/src`. Realm `gno.land/r/dev/lotbook` com testes de criação, lance, saque, liquidação e cancelamento. Sem inscrição e sem envio.
- Faucet da Onyx no ar (`faucet.onyx.testnets.gno.land` health 200), mas o drip via API devolve `invalid captcha request`. O deploy na testnet espera o captcha no hub (endereço g17vlcuvltekrkgt6wwk0wn6etf58hlpmqp9whfg). Desenvolvimento local não depende disso.
- 23/11/2026 22:48 BRT — L1 concluída: revisão do leilão inglês; adicionada proteção contra overflow em `HighestBid + Increment` e testes de borda para input inválido, lance após prazo, saque zerado/repetido, settle duplicado, isolamento entre lotes e snapshot de `GetLot`. `./scripts/test.sh`: 16/16 testes passaram. `Withdraw` zera o saldo pendente antes do envio, e a falha de envio reverte atomicamente no modelo de transações; sem callbacks para reentrância no fluxo atual do Gno. Próximo: L2 (anti-sniping + saque).
- 23/11/2026 23:59 BRT — L2 concluída: lance nos últimos 120 s estende o prazo em 120 s (extensões podem se repetir); teste garante que lance fora da janela não altera prazo. Reforço de saque: teste verifica reembolsos de dois lotes agregados, pagamento de 30 ugnot e saldo pendente zerado após saque. `./scripts/test.sh`: 19/19 passaram; `git diff --check` limpo; `secrets/` e `keypass` continuam ignorados. Sem deploy, inscrição ou envio. Próximo: L3 (sealed-bid commit-reveal).
