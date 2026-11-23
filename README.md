# Lotbook

Casa de leilão em inglês, on-chain, para o hackathon [Gnome Tavern](https://dorahacks.io/hackathon/gnome-tavern) da Gno.land. O nome não usa o prefixo "Gno" (isso desclassifica).

O realm aceita lotes com reserva e incremento, recebe lances em `ugnot` com escrow, devolve o lance deslocado via `Withdraw` e liquida depois do prazo. O catálogo e a ficha do lote renderizam em Markdown no gnoweb.

## Desenvolvimento local (sem faucet)

O toolchain oficial está em `~/.gno/bin` (v1.8.0) e o `GNOROOT` em `~/.gno/src`.

```bash
source scripts/env.sh
./scripts/test.sh
./scripts/dev.sh   # gnoweb em http://127.0.0.1:8888
```

O `gnodev` pré-financia as chaves do keybase local, inclusive `devtest`. Não precisa de faucet para desenvolver nem para os testes.

## Testnet Onyx (só na hora do deploy)

A submissão exige o realm no ar em [Onyx](https://docs.gno.land/resources/gnoland-networks) (`onyx-1`, RPC `https://rpc.onyx.testnets.gno.land:443`). Tokens de teste saem do [faucet oficial](https://faucet.gno.land). Ver `DAVI_ACAO.md`.

A chave de testnet, se existir, fica em `secrets/` (gitignore, permissão 600). Nunca cole mnemônico ou senha no chat ou no git.

## Documentação

- [REGRAS_OFICIAIS.md](REGRAS_OFICIAIS.md) — regulamento do hackathon
- [PLANO.md](PLANO.md) — trilha, ideia e fases
- [DAVI_ACAO.md](DAVI_ACAO.md) — o que falta o Davi fazer
- [STATUS_COMP.md](STATUS_COMP.md) — estado atual
