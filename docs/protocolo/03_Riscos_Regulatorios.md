# Riscos regulatórios e de conformidade

Objetivo: descobrir **cedo** (na etapa 2 do fluxo) o que a lei, o regulador ou a plataforma exigem, e registrar em `docs/risk-register.md`. Isto é um roteiro de triagem, não parecer jurídico. Cada item que se aplicar deve ser confirmado na **fonte primária** (texto da lei, norma do regulador, termos da plataforma) com a data da consulta anotada. Dúvida jurídica real vai para advogado, e quem decide é o Davi.

## Triagem (responder para todo projeto, no início e a cada 180 dias; 90 em N3)

| Pergunta | Se sim, avaliar |
|---|---|
| Coleta, guarda ou trata dado de pessoa (nome, CPF, e-mail, telefone, localização, imagem, voz, dado de menor)? | **LGPD** |
| Tem hardware que emite ou recebe rádio (celular, Wi-Fi, Bluetooth, GNSS ativo, LoRa)? | **ANATEL** |
| Toca em veículo, barramento CAN, freio, direção, ou pode causar dano físico? | Segurança funcional, norma de veículos, responsabilidade civil |
| Vende ou presta serviço a consumidor? | **CDC**, política de troca, termos |
| Registra acesso de usuários na internet? | **Marco Civil da Internet** (guarda de registros) |
| Envia e-mail, WhatsApp ou SMS em massa? | LGPD (base legal e opt-out), regras do provedor e da plataforma |
| Processa pagamento ou dado de cartão? | PCI DSS, instituição financeira, nota fiscal |
| Participa de licitação, credenciamento ou edital? | Lei de licitações e o edital |
| Usa conteúdo, marca, música, imagem ou modelo de terceiros ou gerado por IA? | Direitos autorais, licença do modelo, termos da plataforma |
| Usa biblioteca de código aberto ou dataset? | Licença (copyleft, uso comercial, atribuição) |
| Participa de competição ou programa com regras? | ToS, elegibilidade (país, idade, estudante), licença do prêmio, uso de IA, reuso |
| Publica em rede social ou marketplace? | Termos da plataforma, limites de automação, publicidade |
| Envolve exportação, criptografia forte ou dado fora do Brasil? | Transferência internacional de dados (LGPD), controles de exportação |

## LGPD: mínimo para qualquer projeto que trate dado pessoal

1. **Inventário**: quais dados, de quem, para quê, onde ficam, quem acessa, por quanto tempo (tabela em `risk-register.md`).
2. **Base legal** para cada finalidade (consentimento, execução de contrato, legítimo interesse etc.), escrita.
3. **Minimização e retenção**: coletar só o necessário, prazo de descarte definido e automatizado.
4. **Direitos do titular**: caminho para acesso, correção, exclusão e portabilidade, com prazo de resposta.
5. **Segurança**: criptografia em trânsito e em repouso, controle de acesso, registro de acesso, backup testado (`02_Seguranca.md`).
6. **Operadores e transferência internacional**: lista de fornecedores que recebem dado (nuvem, e-mail, IA) e onde processam; cláusulas e base para envio ao exterior.
7. **Incidente**: plano e responsável; comunicação à ANPD e aos titulares no prazo da regulamentação vigente (conferir o prazo atual na fonte da ANPD).
8. **Relatório de impacto (RIPD)** quando o tratamento for de alto risco: localização contínua de pessoas (telemetria de motoristas), dado sensível, dado de menor, monitoramento em larga escala. Em N3 com dado pessoal, o RIPD é obrigatório antes do piloto.
9. **IA e dado pessoal**: enviar dado pessoal a API externa de modelo só com base legal e fornecedor listado; o padrão é anonimizar.
10. Para menores de idade, consentimento do responsável e proibição de perfilamento comercial.

## ANATEL: hardware com rádio

1. Produto de telecomunicações precisa de **certificação e homologação** antes de ser vendido ou instalado em escala. Conferir a norma de avaliação da conformidade vigente e a categoria do produto.
2. Atalho que reduz risco: usar **módulo de comunicação já homologado** e documentar o número da homologação; a placa final ainda pode exigir avaliação conforme a integração.
3. Registrar no `risk-register.md`: o que emite rádio, a frequência, o módulo, quem homologa, prazo e custo, e se o piloto em campo é permitido sem homologação (normalmente não é para venda; para ensaio, confirmar a exceção na fonte).
4. Nenhuma instalação em veículo de cliente antes da conclusão desse item (portão humano).

## Veículos e segurança funcional

- Só escuta no CAN. Escrita no barramento exige análise de segurança e decisão escrita do Davi.
- Antifurto, bloqueio de partida ou corte de combustível a distância têm risco físico e jurídico: tratar como N3, com análise de falha (FMEA simplificada) e responsabilidade contratual definida antes.
- Verificar normas e resoluções de rastreadores e do fabricante do veículo (garantia, homologação). Marcar `[A VERIFICAR NA FONTE]` até conferir.

## Competições e plataformas

- Antes de gastar tokens: elegibilidade (país, idade, estudante, residência), licença do que se entrega, regras de IA e de reuso, uso de dados externos, limites de envio.
- Registro obrigatório em `QUALIDADE.md` ou `docs/spec.md`: link das regras, data da leitura, o que foi lido.
- Já tivemos erro de elegibilidade (Devpost exclui Brasil nas exceções padrão). Conferir antes de construir.

## Registro de riscos (`docs/risk-register.md`)

Uma linha por risco: ID, categoria, descrição, probabilidade, impacto, severidade, mitigação, dono, status, data da última revisão. Risco alto sem mitigação e dono reprova o gate em N2 e N3. Revisão obrigatória a cada 180 dias (N2) ou 90 dias (N3), e a cada mudança de escopo, fornecedor ou mercado. O arquivo traz `Última revisão: AAAA-MM-DD`, que o gate lê.
