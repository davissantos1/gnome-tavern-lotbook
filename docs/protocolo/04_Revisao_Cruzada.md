# Revisão cruzada

## Princípio

Revisor de **família diferente** do construtor, com mandato de reprovar, que **não corrige**: escreve testes que provam cada achado. Foi assim que o marco M1 do Truck_Telemetry fechou 10 achados (2 críticos de protocolo) que 93% de cobertura não tinha pego.

## Quando

| Nível | Exigência |
|---|---|
| N0 | Nenhuma |
| N1 | Revisão de um segundo agente só nos pontos de envio, publicação e condições de parada |
| N2 | 1 revisão independente por release, mais `seguranca` em rodada |
| N3 | 1 revisão por marco, mais rodada fria antes do aceite, mais `seguranca` completa |

## Quem revisa

| Construtor | Revisor preferido |
|---|---|
| Codex | agy / Argon, ou Claude |
| Claude | Codex ou agy |
| OpenCode (NIM) | Claude ou Codex |
| Qualquer IA numa competição | Duas IAs de famílias diferentes, uma delas fazendo o papel de adversário do juiz |

Registrar `construtor:` e `revisor:` no cabeçalho do arquivo de revisão. O gate reprova se forem iguais.

## Passos

1. **Pacote do revisor**: repositório (somente leitura), critérios de aceite, `docs/spec.md`, `risk-register`, norma ou regra de origem. **Sem** o raciocínio do construtor, para não herdar o viés.
2. **Prompt padrão** (`docs/reviews/TEMPLATE.md`): "tente reprovar; cada achado exige arquivo:linha, evidência e teste que falha; não corrija; não altere testes existentes".
3. **Achados** com severidade (Crítico, Alto, Médio, Baixo), status e **teste `xfail(strict=True)`** em `tests/review_<marco>/`.
4. **Triagem pelo planejador** (Claude de ponta): confirma ou descarta cada achado abrindo o arquivo:linha. Revisor também erra e inventa; achado sem evidência é descartado e a razão fica registrada.
5. **Correção** pelo construtor. Marco só fecha quando todo `xfail` virou teste normal.
6. **Reverificação**: mesma suíte, mais `gate_check.py --full --run`.

## Rodada fria (N3)

IA que **não viu** nenhum histórico recebe só o repositório e os critérios de aceite, com a instrução de tentar reprovar. Tudo que achar entra no registro, mesmo se descartado depois. Roda de preferência à noite, na cota ociosa.

## O que o revisor deve olhar sempre

1. Testes batem com a **fonte primária** (norma, edital, regra da competição, spec), não com o que o código já faz?
2. Dados de teste ou simulados chegam ao modo real? (separação `dry_run` / simulado / real)
3. Métrica local é a mesma do juiz? Foi reproduzido pelo menos um resultado oficial conhecido?
4. Afirmações de status têm comando e data?
5. Fuzz, valores extremos e "não disponível" (`0xFF`) tratados nas entradas externas?
6. Falhas previstas (link cai, relógio volta, chave expira, API devolve 422) têm teste ou justificativa?
7. Segurança: itens de `02_Seguranca.md` e skill `seguranca`.
8. Conformidade: `risk-register.md` cobre o que mudou?
