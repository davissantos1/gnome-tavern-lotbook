MELHOR_SCORE: nenhum ainda (competição julgada; 16/16 testes locais passando, sem deploy na Onyx)
PROXIMO_PASSO: L2 — implementar anti-sniping e reforçar o padrão de saque, com testes de limite.

# Status — Gnome Tavern / Lotbook

- 23/11/2026 (America/Sao_Paulo): pasta criada, regras oficiais lidas, ideia Lotbook escolhida, toolchain Gno v1.8.0 em `~/.gno/bin`, GNOROOT em `~/.gno/src`. Realm `gno.land/r/dev/lotbook` com testes de criação, lance, saque, liquidação e cancelamento. Sem inscrição e sem envio.
- Faucet da Onyx no ar (`faucet.onyx.testnets.gno.land` health 200), mas o drip via API devolve `invalid captcha request`. O deploy na testnet espera o captcha no hub (endereço g17vlcuvltekrkgt6wwk0wn6etf58hlpmqp9whfg). Desenvolvimento local não depende disso.
- 23/11/2026 22:48 BRT — L1 concluída: revisão do leilão inglês; adicionada proteção contra overflow em `HighestBid + Increment` e testes de borda para input inválido, lance após prazo, saque zerado/repetido, settle duplicado, isolamento entre lotes e snapshot de `GetLot`. `./scripts/test.sh`: 16/16 testes passaram. `Withdraw` zera o saldo pendente antes do envio, e a falha de envio reverte atomicamente no modelo de transações; sem callbacks para reentrância no fluxo atual do Gno. Próximo: L2 (anti-sniping + saque).
