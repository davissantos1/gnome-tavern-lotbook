MELHOR_SCORE: nenhum ainda (competição julgada; 22/22 testes locais passando, sem deploy na Onyx)
PROXIMO_PASSO: Davi obter ugnot pelo faucet manual; então concluir deploy reproduzível e validar gnoweb na Onyx.

# Status — Gnome Tavern / Lotbook

- 24/11/2026 00:48 BRT — avanço de produto/documentação: ficha inglesa agora mostra histórico cronológico de lances (UTC, endereço e valor); commits sealed continuam ocultos durante a fase de commit. README convertido para inglês e atualizado com as decisões do sealed-bid. Gnoweb local `/r/dev/lotbook` respondeu HTTP 200. `scripts/dev.sh` passou a usar home gravável em `.tmp/gnodev-home` e filtra campo de chave de teste da saída do node. `OMP_NUM_THREADS=4 ./scripts/test.sh`: 22/22; `git diff --check` limpo.
- Verificação de pré-condição Onyx: consulta pública de saldo via `gnokey query bank/balances/<endereço> -remote https://rpc.onyx.testnets.gno.land:443` retornou `height: 0` e `data: ""`; não há evidência utilizável de saldo. Nenhuma transação ou deploy executado.
- L1–L3 concluídas. L4 local validada previamente: gnodev carregou o pacote e gnoweb local respondeu HTTP 200; a parte Onyx continua aguardando faucet/captcha manual.
- Tentativa/limitação: consulta RPC de saldo não confirmou ugnot (resposta sem altura/dados); por segurança, deploy permanece suspenso.
- Próximo passo concreto: Davi obter ugnot no faucet oficial de Onyx e confirmar saldo; depois preparar e validar deploy sem expor a chave. Nenhuma inscrição, aceite de termos, transmissão, push ou envio. Nenhum processo local deixado em execução.
