# Plano — Lotbook no Gnome Tavern

## Escolha

Trilha principal: **realm + dApp + demo no gnoweb**. O produto é o **Lotbook**, uma casa de leilão inglês on-chain em `ugnot`.

Não há prêmios por trilha. São 16 prêmios iniciais (1º, 2º e 14 Builder Awards), e cada projeto leva no máximo um. A aposta é um produto completo e polido o bastante para competir pelo 1º/2º e, se o júri estiver mais conservador, ainda caber com folga num Builder Award. Por isso a ideia junta contrato com estado, fluxo que uma pessoa usa de verdade, e uma página clara no gnoweb (os 20% de docs/demo).

Por que esta ideia, e não um token isolado, um CLI ou mais um counter:

- O Davi é leiloeiro de ofício (Gama). Regras de reserva, incremento, escrow e liquidação saem com cara de produto, não de tutorial.
- É original no ecossistema da Gno.land (não é outro GRC20 genérico).
- Supports genuine use by multiple wallet addresses; retention awards are discretionary and require live mainnet use and continued development.
- O desenvolvimento e os testes rodam 100% no `gnodev` local, **sem faucet**. Isso evita a esculhambação de testnet que travou o Aevum.
- O nome **Lotbook** não usa o prefixo "Gno".

Escopo do esqueleto já no repositório (`realms/lotbook`):

- `CreateLot` — lote com título, descrição, reserva, incremento e prazo
- `Bid` — lance em `ugnot` (`-send`), só por EOA, com piso de reserva/incremento
- `Withdraw` — saque do lance deslocado (ou de lote invendido)
- `Settle` — depois do prazo, paga o vendedor se a reserva foi atingida
- `Cancel` — só o vendedor, e só se ainda não houve lance
- `Render` — catálogo e ficha do lote no gnoweb

Os testes (`./scripts/test.sh`) cobrem criação, regras de lance, saque, liquidação, cancelamento e páginas.

## Fases

O trabalho pesado de implementação entra no supervisor **depois do Even Realities** (prazo 29/11). Até lá, o esqueleto e os testes locais já avançam quando houver vaga, mas não competem com o Even.

1. **Esqueleto e testes locais** (feito em 23/11) — realm, `gno test`, `gnodev`, docs, chave de testnet isolada.
2. **Produto** — mais de um tipo de leilão se couber (holandês ou envelope fechado), histórico de lances na ficha, taxa opcional de praça, mensagens de erro claras, `gno fmt`/`lint`, mais testes de abuso (lance depois do fim, settle cedo, reentrância de saque).
3. **UX no gnoweb** — catálogo e ficha bem resolvidos, talvez uma página "meus lotes / meus lances".
4. **README em inglês, roteiro de vídeo e texto da submissão** em `SUBMISSAO_CANDIDATA.md`.
5. **Deploy na testnet Onyx** — só com tokens no faucet (ver `DAVI_ACAO.md`). Script de `addpkg` sem imprimir chave. Link do gnoweb/Onyx no README.
6. **Envio no DoraHacks** — somente o Davi, quando autorizar. Repo público, vídeo e descrição.

O mainnet deployment is now a required release artifact under the organizer's 2026-12-11 update. It is permanent and must only proceed after the final Claude review, a fresh rule check, a successful `-simulate only` estimate, and verified deployer funds. Retention and community growth remain post-submission work; winner-only KYC is not part of the build package.

## Tokens e testnet

Ver `DAVI_ACAO.md`. Resumo operacional:

- Local: `gnodev` pré-financia contas; zero faucet.
- Testnet atual: Onyx, chain id `onyx-1`, RPC `https://rpc.onyx.testnets.gno.land:443` (também `https://rpc.latest.testnets.gno.land:443`).
- Faucet oficial: https://faucet.gno.land (hub). O drip JSON-RPC da Onyx responde em `https://faucet.onyx.testnets.gno.land/` (`POST` método `drip`). Não pede ETH/USDT/USDC de mainnet, ao contrário do faucet da Aevum.
- `gnokey` só assina; quem libera token é o faucet.
