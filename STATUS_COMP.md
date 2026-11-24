MELHOR_SCORE: nenhum ainda (competição julgada; 21/21 testes locais passando, sem deploy na Onyx)
PROXIMO_PASSO: L4 — obter ugnot pelo faucet manual; então preparar e validar o deploy reproduzível na Onyx.

# Status — Gnome Tavern / Lotbook

- 23/11/2026: pasta criada, regras oficiais lidas, ideia Lotbook escolhida, toolchain Gno v1.8.0, realm com testes iniciais. Sem inscrição ou envio.
- Faucet da Onyx exige captcha no hub; a API retorna `invalid captcha request`. O deploy depende de ugnot obtido pelo Davi no faucet; desenvolvimento local não depende disso.
- 23/11/2026 22:48 BRT — L1: revisão do leilão inglês; proteção contra overflow em `HighestBid + Increment` e testes de borda para input inválido, lance após prazo, saque zerado/repetido, settle duplicado, isolamento entre lotes e snapshot de `GetLot`. `./scripts/test.sh`: 16/16.
- 23/11/2026 23:59 BRT — L2: anti-sniping com janela/extensão de 120 s e saque agregado de reembolsos. `./scripts/test.sh`: 19/19; `git diff --check` limpo; `secrets/` e `keypass` ignorados.
- 24/11/2026 00:36 BRT — L3: modo sealed-bid com compromisso SHA-256 vinculado a lote/endereço, depósitos fixos, janelas commit/reveal, reembolso por saque, slash de não revelação e desempate pelo menor endereço lexicográfico. Render explica fase e regras; README registra fórmula/fluxo. Testes verificam erro de hash, reveal cedo/duplicado, maior lance, reembolso de perdedor, slash, payout e saque. `OMP_NUM_THREADS=4 ./scripts/test.sh`: 21/21; `gno fmt` aplicado; `git diff --check` limpo. Gas local do teste de settlement sealed: 13.928.527 (diagnóstico do runner, não estimativa de gas da rede).
- Tentativa que falhou durante implementação: asserção de settle antecipado usava deadline já vencido; corrigido o fixture para manter a janela aberta e depois avançar o prazo. Também removido `fmt`, que `gno test` aceita, mas o node runtime não importa. A versão final passa no teste e no node.
- 24/11/2026 00:39 BRT — L4 (parcial): `gnodev local realms/lotbook` carregou o pacote após corrigir o import. Gnoweb local `/r/dev/lotbook` respondeu HTTP 200; título, texto do catálogo e estado vazio conferidos. Processo encerrado. Sem deploy: faucet ainda depende do captcha manual do Davi.
- Próximo passo concreto: L4 — Davi obter ugnot pelo faucet Onyx e informar saldo disponível; depois preparar/validar o deploy reproduzível. Nenhuma transmissão executada.

Sem inscrição, aceite de termos, deploy, transmissão, push ou envio. Nenhum processo local deixado em execução.
