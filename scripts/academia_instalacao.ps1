# Chamado pelo iniciador Windows enquanto ele detem o bloqueio do projeto Compose.
function New-AcademiaEnvironment {
    param([string]$Raiz, [string]$Caminho)

    $conteudo = [IO.File]::ReadAllText((Join-Path $Raiz '.env.compose.example'))
    $gerador = [Security.Cryptography.RandomNumberGenerator]::Create()
    try {
        foreach ($chave in @('POSTGRES_PASSWORD', 'DB_PASSWORD', 'FACE_DB_PASSWORD')) {
            $bytes = New-Object byte[] 24
            $gerador.GetBytes($bytes)
            $valor = [BitConverter]::ToString($bytes).Replace('-', '').ToLowerInvariant()
            $linha = "ACADEMIA_COMPOSE_$chave="
            $conteudo = $conteudo.Replace($linha, "$linha$valor")
        }
    } finally {
        $gerador.Dispose()
    }
    $temporario = "$Caminho.$([Guid]::NewGuid().ToString('N')).tmp"
    try {
        [IO.File]::WriteAllText($temporario, $conteudo, [Text.UTF8Encoding]::new($false))
        [IO.File]::Move($temporario, $Caminho)
    } finally {
        [IO.File]::Delete($temporario)
    }
}

function Invoke-AcademiaSetup {
    param([string]$Raiz, [string]$Projeto, [string]$ArquivoEnv, [string[]]$ComposeArgs)

    Write-Host "Instalacao do AcademIA ($Projeto) no Docker Desktop"
    Write-Host 'A primeira instalacao pode demorar. Ela baixa e constroi as imagens.'
    Write-Host 'Em um ambiente usado, conserve um backup antes da atualizacao.'
    if ((Read-Host 'Preparar este projeto agora? [s/N]') -ne 's') {
        throw 'Instalacao cancelada.'
    }

    if (Test-Path -LiteralPath $ArquivoEnv -PathType Leaf) {
        $frontend = & docker.exe @ComposeArgs ps --status running -q frontend
        $estadoFrontend = $LASTEXITCODE
        $backend = & docker.exe @ComposeArgs ps --status running -q backend
        if ($estadoFrontend -ne 0 -or $LASTEXITCODE -ne 0) { throw 'Confira o arquivo de ambiente e o projeto Compose.' }
        if ($frontend -or $backend) { throw 'Encerre o AcademIA antes de preparar ou atualizar esta instalacao.' }
    }

    $email = (Read-Host 'E-mail do administrador inicial (use o mesmo se ja existir)').Trim()
    $nome = (Read-Host 'Nome do administrador [Administrador]').Trim()
    if (-not $nome) { $nome = 'Administrador' }
    if ($email -notmatch '^[^\s@"]+@[^\s@"]+\.[^\s@"]+$' -or $nome.Length -gt 120 -or $nome -match '"') {
        throw 'Informe um e-mail valido e um nome de ate 120 caracteres, sem aspas.'
    }
    $extras = @()
    if ((Read-Host 'Carregar equipamentos e exercicios de demonstracao? [s/N]') -eq 's') {
        $extras += '--catalogo'
    }
    if ((Read-Host 'Baixar os pesos E5 e preparar a base de conhecimento RAG? [s/N]') -eq 's') {
        $extras += '--rag'
    }

    if (-not (Test-Path -LiteralPath $ArquivoEnv -PathType Leaf)) {
        $volumes = & docker.exe --context desktop-linux volume ls --filter "label=com.docker.compose.project=$Projeto" -q
        if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel conferir os volumes do projeto.' }
        if ($volumes) {
            throw 'O projeto ja tem volumes. Restaure o .env.compose original para preservar o acesso aos dados.'
        }
        New-AcademiaEnvironment -Raiz $Raiz -Caminho $ArquivoEnv
    }

    Write-Host 'Validando a configuracao e construindo as imagens...'
    & docker.exe @ComposeArgs config --quiet
    if ($LASTEXITCODE -ne 0) { throw 'O Compose recusou a configuracao.' }
    & docker.exe @ComposeArgs build frontend backend
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao construir as imagens do AcademIA.' }

    Write-Host 'Preparando o banco de dados...'
    & docker.exe @ComposeArgs up -d --wait --wait-timeout 180 db
    if ($LASTEXITCODE -ne 0) { throw 'O banco nao ficou pronto.' }
    & docker.exe @ComposeArgs run --rm --no-deps -T backend alembic -c ../database/alembic.ini upgrade head
    if ($LASTEXITCODE -ne 0) { throw 'As migrations falharam. Confira o banco e execute novamente.' }

    Write-Host 'Defina a senha do administrador no proximo prompt. Use de 10 a 128 caracteres.'
    $data = (Get-Date).ToString('yyyy-MM-dd', [Globalization.CultureInfo]::InvariantCulture)
    & docker.exe @ComposeArgs run --rm --no-deps -e "ACADEMIA_BOOTSTRAP_EMAIL=$email" -e "ACADEMIA_BOOTSTRAP_NOME=$nome" -e "ACADEMIA_BOOTSTRAP_DATA_ADMISSAO=$data" backend python -m scripts.bootstrap_admin @extras
    if ($LASTEXITCODE -eq 10) {
        Write-Warning 'O administrador esta pronto. O catalogo ou o RAG ficou pendente; voce pode repetir o preparo depois.'
    } elseif ($LASTEXITCODE -ne 0) {
        throw 'O preparo do administrador falhou. Confira o e-mail e a senha e tente novamente.'
    }

    & docker.exe @ComposeArgs up -d --no-build --wait --wait-timeout 300
    if ($LASTEXITCODE -ne 0) { throw 'A aplicacao nao ficou pronta. Consulte o guia Compose.' }
    Write-Host "Entre no site com $email. Use os atalhos Iniciar e Encerrar no dia a dia."
    Write-Host 'Para biometria e LLM, consulte o preparo complementar em docs/instalacao/instalacao-compose.md.'
}
