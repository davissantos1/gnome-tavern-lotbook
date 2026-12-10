---
construtor: <IA que implementou>
revisor: <IA de outra família>
marco: <nome>
data: <AAAA-MM-DD>
---
# Revisão cruzada: <marco>

Prompt do revisor: "Tente reprovar este marco. Cada achado exige arquivo:linha, evidência e um teste que falha (`xfail(strict=True)` em `tests/review_<marco>/`). Não corrija. Não altere testes existentes."

## Resumo
Resultado da suíte: `<comando>` em <data>: <saída>.

## Achados

### [REV-01] <título>
Severidade: Crítica | Alta | Média | Baixa
Status: ABERTO | CORRIGIDO | DESCARTADO (motivo)
Onde: `arquivo:linha`
Evidência: <trecho ou comando e saída>
Correção sugerida: <mínima>
Teste: `tests/review_<marco>/test_x.py::nome`

## Triagem do planejador
<quais achados foram confirmados, quais descartados e por quê>
