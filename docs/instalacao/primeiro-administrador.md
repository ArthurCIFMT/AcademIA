# Primeiro administrador

No modo nativo, prepare o PostgreSQL e aplique as migrations até `head`
conforme o [guia do banco](../../database/README.md). Para o modo portátil,
use o [instalador guiado](instalacao-compose.md#instalação-guiada-no-windows) ou
o [bootstrap manual no Compose](instalacao-compose.md#aplicar-migrations-e-criar-o-administrador).
No `.env` local da raiz, mantenha a URL de desenvolvimento e configure a
origem do navegador conforme `.env.example`.

Na pasta `backend/`, informe ao processo o e-mail, o nome e a data de admissão
do responsável pelo ambiente. Escolha credenciais próprias ou dados sintéticos
para a demonstração acadêmica.

```powershell
$env:ACADEMIA_BOOTSTRAP_EMAIL = 'admin@academia.example.test'
$env:ACADEMIA_BOOTSTRAP_NOME = 'Admin de demonstração'
$env:ACADEMIA_BOOTSTRAP_DATA_ADMISSAO = '2026-11-07'
uv run --locked --env-file ../.env python -m scripts.bootstrap_admin
```

O comando solicita a senha sem eco. Em automação, a variável externa
`ACADEMIA_BOOTSTRAP_SENHA` fornece a senha. Repetir o comando com o mesmo
e-mail retorna sucesso e preserva a conta. O bootstrap recusa outro e-mail
quando já existe um administrador e recusa promoção de conta preexistente.

## Ensaio do primeiro login

Inicie a API pelo [guia do backend](../../backend/README.md). O exemplo abaixo
lê a senha no terminal e envia o DTO JSON com a origem configurada. Ajuste
`$origem` se o ambiente usar outro endereço.

```powershell
$origem = 'http://127.0.0.1:5173'
$segredo = Read-Host 'Senha do administrador' -AsSecureString
$senha = [System.Net.NetworkCredential]::new('', $segredo).Password
$corpo = @{ email = $env:ACADEMIA_BOOTSTRAP_EMAIL; senha = $senha } | ConvertTo-Json
$null = Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/api/v1/auth/login' -Headers @{ Origin = $origem } -ContentType 'application/json' -Body $corpo -SessionVariable academiaSessao
$sessao = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/api/v1/auth/session' -WebSession $academiaSessao
$sessao | Select-Object user_id, expires_at
$senha = $null
$corpo = $null
```

A tela **Entrar** usa o mesmo contrato de autenticação acima. No cadastro de
outras contas, o cliente recebe um link de primeiro acesso para definir a senha.
[Prompt das telas de login (IAM-04)](../prompts/02-identidade-pessoas/IAM-04.md) ·
[Contratos de autenticação](../arquitetura/autenticacao.md) ·
[Primeiro acesso no manual](../operacao/README.md#primeiro-acesso).
