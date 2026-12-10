# Competições (N3 com envio irreversível)

O risco principal não é código quebrado: é **otimizar contra um juiz que não é o nosso verificador**. Exemplos nossos: Squares (score local 23,35 contra 28,62 no Kaggle), Name That LLM (notebook ignorava o modelo), Delphi (live contava `dry_run`, texto de teste podia virar evidência real).

## Antes de investir tokens

1. **Elegibilidade e ToS** lidos na fonte, com data: país (Brasil), idade, estudante, licença do prêmio, uso de IA, reuso, dados externos, limite de envios. Registrar em `docs/spec.md`.
2. **Chance mínima de 30%**, com a conta: ranking atual, gap, ritmo de melhora. Abaixo disso não entra na fila.
3. **Portões do Davi** listados: conta, aceite de regras, envio.

## Durante

4. **Réplica do juiz primeiro.** O verificador local só vale depois de reproduzir pelo menos um score oficial conhecido. Antes disso, melhoria local é hipótese.
5. **Validação honesta**: partição por grupo correto, teste no formato exato do envio, notebook de envio rodado fim a fim em ambiente limpo, com o modelo realmente usado.
6. **Sprint do Conselho**: meta única mensurável, duas propostas de IAs diferentes, crítica, implementação, arena (comando e número, nunca "melhorou"), portão.
7. **Modos separados**: `dry_run`, simulado e real em ledgers distintos. Teste automático falha se o real tiver `origem: fixture`.
8. **Evidência real**: nenhum dado, texto ou fonte inventada no modo real, mesmo "só para testar".
9. **Teste de rejeição**: rodar o pacote contra as regras de formato, limite, tempo, internet e dependências.

## Antes de dizer "pronto"

10. **Margem contra desclassificação**: se o mínimo é 10 envios válidos, preparar 12–15; nunca margem zero.
11. **Revisão cruzada** por IA de outra família, mais rodada fria.
12. **Pacote para o Davi**: resultado medido, o que não foi medido, riscos de ToS, passos de envio. Ninguém envia no lugar dele.
13. **STATUS honesto**: nada de "100/100" ou "chance alta" sem comando e número.

## Orçamento de tokens

Gastar a cota semanal em trabalho que mexe no leaderboard (réplica do juiz, CV honesta, busca local nos pontos que mais pontuam). Cota ociosa da noite vai para rodada fria e mutação, não para melhorar score local que o juiz já rejeitou.
