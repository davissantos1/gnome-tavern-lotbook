# Ações do Davi — Gnome Tavern (Lotbook)

Nada de inscrição, aceite de termos ou envio por enquanto. O agente não cria conta no DoraHacks e não publica o repositório.

## Agora (você não precisa mexer)

- O projeto está em `/home/davi/Work/Research/Oportunidades_Programacao_Competitiva/DoraHacks_GnomeTavern`, com git local.
- Testes do realm passam no `gno test` (`./scripts/test.sh`). O `gnodev` local não usa faucet.
- Carteira **só de testnet** gerada em 23/11/2026. Endereço público: `g17vlcuvltekrkgt6wwk0wn6etf58hlpmqp9whfg` (também em `secrets/address`). Chave, mnemônico e senha ficam em `secrets/` (gitignore, permissão 600) e não devem ir para o chat nem para o git.

## Tokens da testnet Onyx — como obter, e se dá para fazer sem você

Há três caminhos, do mais autônomo para o que pede um clique:

1. **Desenvolver e testar: sim, sem você.** `gnodev` sobe uma chain local, implanta o realm e pré-financia `devtest` e qualquer chave do keybase local. Fonte: https://docs.gno.land/resources/gnodev
2. **A API do faucet oficial está no ar, mas exige captcha.** Em 23/11/2026 o `POST https://faucet.onyx.testnets.gno.land/` (método JSON-RPC `drip`) respondeu HTTP 200 com `invalid captcha request`. O `GET /health` já tinha respondido 200, e o hub https://faucet.gno.land (e o atalho https://onyx.testnets.gno.land/faucet) apontam para esse endpoint. Ele **não** exige ETH/USDT/USDC na Ethereum mainnet — só o endereço `g1…` e o captcha do site. O script `./scripts/request_faucet.sh` fica pronto, mas sozinho não passa do captcha.
3. **Próxima ação para L4: obter ugnot na Onyx com um clique, sem carteira de mainnet.** Abra https://faucet.gno.land, escolha **onyx-1**, cole `g17vlcuvltekrkgt6wwk0wn6etf58hlpmqp9whfg` e resolva o captcha. Tokens costumam chegar em segundos. Confirme com:
   `gnokey query bank/balances/g17vlcuvltekrkgt6wwk0wn6etf58hlpmqp9whfg -remote https://rpc.onyx.testnets.gno.land:443`
   Avise o Codex depois de confirmar o saldo para continuar a validação do deploy. Nenhuma transmissão ocorrerá sem ugnot disponível.
   O deploy reproduzível está preparado em `./scripts/deploy_onyx.sh`; exige saldo confirmado de pelo menos 1.005.000 ugnot e confirmação digitada antes de transmitir `addpkg`. O script consulta a RPC e interrompe se o saldo não vier confirmado.
   Se o hub recusar, o plano B é perguntar no Discord oficial (`#gnome-tavern-hackathon`, https://discord.gg/gnoland). O plano C, só para desenvolvimento, continua sendo o `gnodev` local — o deploy na Onyx pode esperar até perto do envio (depois do Even Realities, antes de 17/12/2026 22:00 BRT).

Não use a carteira pessoal nem a chave `devtest` (mnemônico público) na testnet ou na mainnet.

## Só quando você autorizar, mais para a frente

- Criar conta / inscrever no https://dorahacks.io/hackathon/gnome-tavern e aceitar os termos (isso é seu).
- Tornar o repositório público, ou criar um repo público novo, na hora do envio.
- Enviar o projeto no DoraHacks (link do deploy na Onyx, repo, README, vídeo, descrição). Prazo: **17/12/2026 22:00 BRT**.
- Se ganhar: KYC até 22/12/2026 e informar um endereço Gno.land para receber GNOT (ou USDC, se o organizador exigir). Impostos são seus.

O supervisor só vai puxar este projeto com força **depois do Even Realities** (fecha 29/11). Até lá o esqueleto já está pronto para o Codex continuar quando houver vaga.
