# Segurança: mínimo obrigatório e validação global

Segurança é validada em três camadas: **a cada commit**, **a cada PR/marco** e **globalmente** (auditoria completa antes do release e periodicamente). O mínimo abaixo vale para todo projeto; o nível só aumenta a profundidade.

## Camada 1: a cada commit (automática, segundos)

| Controle | Ferramenta | Nível |
|---|---|---|
| Segredos no que vai ser commitado | `gitleaks protect --staged` via pre-commit | todos |
| Arquivo sensível rastreado (`.env`, `*.pem`, `*.key`) | `gate_check.py` | todos |
| Chave privada, merge pendente, arquivo grande | hooks do `pre-commit` | todos |
| Código muda sem teste | `gate_check.py --staged` | N1 aviso, N2+ reprova |
| Formatação e lint | ruff / eslint / equivalente | todos |

Credencial em teste ou mock é sempre gerada em runtime (`secrets.token_urlsafe`, `crypto.randomUUID`). String fixa tipo `password: "..."` dispara varredura de segredos e é proibida.

## Camada 2: a cada PR e a cada marco (CI e revisão)

| Controle | Ferramenta | Nível |
|---|---|---|
| SAST (injeção, desserialização, crypto fraca, SSRF, path traversal) | `semgrep scan --config p/security-audit --config p/owasp-top-ten` (cache offline em `make security`) | N1 aviso, N2+ reprova |
| Dependências com CVE conhecida | `pip-audit` / `npm audit --audit-level=high` / `govulncheck` / `cargo audit` | N1 aviso, N2+ reprova |
| Segredos no histórico inteiro | `gitleaks detect` | todos |
| SBOM do release | `syft` ou `cyclonedx` anexado à release | N2+ |
| Imagem de container | `trivy image` quando houver Dockerfile | N2+ |
| Revisão de segurança do que mudou | skill `seguranca` em modo **Rodada** | N2+ a cada marco |
| Permissões do CI mínimas | `permissions: contents: read` por padrão; ações fixadas por versão | todos |
| Dependência nova revisada (manutenção, licença, supply chain) | item no PR | todos |

## Camada 3: validação global (periódica e pré-release)

| Controle | Quando | Nível |
|---|---|---|
| Auditoria completa com a skill `seguranca` (blocos A–G do checklist, matriz Go/No-Go) | antes de cada release | N2+ |
| Modelo de ameaças atualizado (`docs/threat-model.md`) | a cada mudança de arquitetura e a cada 90 dias | N2+ |
| Rodada fria por IA que não viu o histórico, com mandato de reprovar | antes do aceite | N3 |
| Teste dinâmico em ambiente descartável: IDOR entre contas, payload gigante, concorrência, webhook duplicado, fuzz das entradas | a cada marco | N2: essenciais; N3: todos |
| Rotação de credenciais e revisão de acessos (GitHub, runners, nuvem, `pass`) | a cada 90 dias | N2+ |
| Restauração de backup testada | a cada 90 dias | N2+ com dados |
| Simulação de incidente (vazamento de chave, dispositivo comprometido) | a cada 180 dias | N3 |

## Regras de construção (valem para todos os níveis com backend, dados ou dispositivo)

1. Preço, permissão e autorização são recalculados no servidor; o cliente nunca decide.
2. Segredos só no servidor, fora do Git; `.env.example` com valores falsos.
3. Toda consulta é filtrada pelo usuário autenticado (IDOR é o erro mais comum de código gerado por IA).
4. Webhooks idempotentes, com assinatura verificada e limite de tamanho.
5. Entrada externa é hostil: validar tipo, tamanho, formato e intervalo na fronteira; falhar fechado.
6. Menor privilégio em tokens, contas de serviço e runners; credenciais de vida curta quando possível.
7. TLS em tudo; nenhum segredo em URL ou log; mensagens de erro não vazam detalhe interno.
8. Dispositivos e veículos: **somente escuta** em barramentos como o CAN, a menos que haja decisão escrita do Davi e análise de segurança funcional; atualização de firmware assinada; identidade por dispositivo (mTLS).
9. Dados pessoais: coletar o mínimo, definir retenção, criptografar em trânsito e em repouso, registrar acessos.
10. Código de IA é tratado como código de terceiro: revisado, testado e escaneado como qualquer outro.

## Formato de achado de segurança

`[SEC-xx] título (CWE-xxx), Severidade: Crítica|Alta|Média|Baixa, Status: ABERTO|CORRIGIDO|ACEITO`
Onde (arquivo:linha), Evidência (trecho ou comando e saída), Exploração, Correção mínima, **teste de regressão**.
Achado sem evidência não é achado. Crítico ou alto em aberto bloqueia merge (N2+) e aceite (N3). Aceitar um risco exige dono, motivo e data em `docs/risk-register.md`.

## Resposta a incidente (mínimo)

1. Conter (revogar chave, desligar acesso), depois investigar.
2. Registrar linha do tempo em `docs/retro/` e na AI Memory.
3. Se envolver dado pessoal, seguir `03_Riscos_Regulatorios.md` (comunicação à ANPD e aos titulares dentro do prazo vigente).
4. Todo incidente gera um teste, um gate ou uma regra nova no modelo.
