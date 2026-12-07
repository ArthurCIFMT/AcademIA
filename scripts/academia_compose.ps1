[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateSet('instalar', 'iniciar', 'encerrar')]
    [string]$Acao,
    [switch]$SemNavegador
)

$ErrorActionPreference = 'Stop'

function Get-DockerEngineType {
    $ErrorActionPreference = 'SilentlyContinue'
    $tipo = & docker.exe --context desktop-linux info --format '{{.OSType}}' 2>$null
    if ($LASTEXITCODE -eq 0) { return $tipo }
}

try {
    $raiz = Split-Path -Parent $PSScriptRoot
    $local = Join-Path $raiz 'iniciador.compose.local.json'
    $arquivoCompose = Join-Path $raiz 'compose.yaml'
    $arquivoEnv = Join-Path $raiz '.env.compose'
    $projeto = 'academia-portatil'

    if (Test-Path -LiteralPath $local) {
        $config = Get-Content -LiteralPath $local -Encoding UTF8 -Raw | ConvertFrom-Json
        if ($config.projeto -isnot [string] -or $config.projeto -cnotmatch '^[a-z0-9][a-z0-9_-]{0,63}$' -or
            $config.compose -isnot [string] -or $config.env -isnot [string] -or
            -not [IO.Path]::IsPathRooted($config.compose) -or -not [IO.Path]::IsPathRooted($config.env)) {
            throw 'Confira projeto, compose e env em iniciador.compose.local.json. Informe caminhos absolutos.'
        }
        $projeto = $config.projeto
        $arquivoCompose = $config.compose
        $arquivoEnv = $config.env
    }

    if ($Acao -eq 'instalar' -and [IO.Path]::GetFullPath($arquivoCompose) -ne (Join-Path $raiz 'compose.yaml')) {
        throw 'Este atalho aponta para outra copia. Execute Instalar AcademIA.cmd na pasta que deseja instalar.'
    }
    $novoAmbiente = $Acao -eq 'instalar' -and -not (Test-Path -LiteralPath $local)
    if (-not (Test-Path -LiteralPath $arquivoCompose -PathType Leaf) -or
        (-not $novoAmbiente -and -not (Test-Path -LiteralPath $arquivoEnv -PathType Leaf))) {
        throw 'Prepare o ambiente Compose pelo guia docs/instalacao/instalacao-compose.md.'
    }
    if (-not (Get-Command docker.exe -ErrorAction SilentlyContinue)) {
        throw 'Docker Desktop precisa estar instalado e docker.exe precisa estar no PATH.'
    }

    $mutex = [Threading.Mutex]::new($false, "Local\AcademIA-Compose-$projeto")
    $bloqueioObtido = $false
    try {
        try {
            $bloqueioObtido = $mutex.WaitOne(0)
        } catch [Threading.AbandonedMutexException] {
            $bloqueioObtido = $true
        }
        if (-not $bloqueioObtido) {
            throw 'Aguarde a abertura ou o encerramento do AcademIA em andamento.'
        }

        $tipo = Get-DockerEngineType
        if (-not $tipo -and $Acao -ne 'encerrar') {
            Write-Host 'Iniciando Docker Desktop...'
            & docker.exe desktop start --timeout 120
            if ($LASTEXITCODE -ne 0) {
                throw 'Abra o Docker Desktop em modo de conteineres Linux e tente de novo.'
            }
            $tipo = Get-DockerEngineType
        }
        if ($tipo -ne 'linux') {
            throw 'O Docker Desktop Linux esta indisponivel. Confira o estado do Docker Desktop.'
        }

        $compose = @('--context', 'desktop-linux', 'compose', '-p', $projeto,
            '--env-file', $arquivoEnv, '-f', $arquivoCompose)
        if ($Acao -eq 'encerrar') {
            Write-Host "Encerrando AcademIA ($projeto)..."
            & docker.exe @compose --profile simulador stop
            if ($LASTEXITCODE -ne 0) { throw 'O Compose nao confirmou o encerramento.' }
            Write-Host 'AcademIA encerrado. Os volumes permanecem salvos.'
        } else {
            if ($Acao -eq 'instalar') {
                . (Join-Path $PSScriptRoot 'academia_instalacao.ps1')
                Invoke-AcademiaSetup -Raiz $raiz -Projeto $projeto -ArquivoEnv $arquivoEnv -ComposeArgs $compose
            } else {
                Write-Host "Iniciando AcademIA ($projeto)..."
                & docker.exe @compose up -d --no-build --pull never --no-recreate --wait --wait-timeout 300
                if ($LASTEXITCODE -ne 0) {
                    throw 'O Compose nao atingiu a prontidao. Confira a preparacao e o status dos conteineres.'
                }
            }
            $endereco = & docker.exe @compose port frontend 8080
            if ($LASTEXITCODE -ne 0 -or $endereco -isnot [string] -or
                $endereco -notmatch '^127\.0\.0\.1:[0-9]{1,5}$') {
                throw 'O Compose nao confirmou uma porta web em 127.0.0.1.'
            }
            $site = "http://$endereco"
            $saude = Invoke-RestMethod -UseBasicParsing -Uri "$site/api/health" -TimeoutSec 10 -MaximumRedirection 0
            if ($saude.status -ne 'ok') { throw 'A API nao confirmou a prontidao.' }
            Write-Host "AcademIA pronto em $site"
            if (-not $SemNavegador) { Start-Process $site }
        }
    } finally {
        if ($bloqueioObtido) { $mutex.ReleaseMutex() }
        $mutex.Dispose()
    }
} catch {
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
exit 0
