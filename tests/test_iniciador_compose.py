"""Exercita o atalho Compose com dependências controladas no PowerShell."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
POWERSHELL = shutil.which("powershell.exe")
pytestmark = pytest.mark.skipif(not POWERSHELL, reason="Requer Windows PowerShell")

HARNESS = """
param($Launcher, $Action, $Journal, $Scenario)
$global:AcademiaTestJournal = $Journal
$global:AcademiaTestScenario = $Scenario
$global:AcademiaTestDesktop = $Scenario -ne 'desktop-fechado'
function docker.exe {
    Add-Content -LiteralPath $global:AcademiaTestJournal -Encoding UTF8 -Value ($args -join '|')
    $global:LASTEXITCODE = 0
    if ($args -contains 'info') {
        if ($global:AcademiaTestDesktop) { 'linux' } else { $global:LASTEXITCODE = 1 }
    } elseif ($args[0] -eq 'desktop') {
        $global:AcademiaTestDesktop = $true
    } elseif ($args -contains 'volume' -and $global:AcademiaTestScenario -eq 'volumes-existentes') {
        'academia-portatil_db'
    } elseif ($args -contains 'ps' -and $global:AcademiaTestScenario -eq 'em-uso') {
        'container-ativo'
    } elseif ($args -contains 'alembic' -and $global:AcademiaTestScenario -eq 'migration-falha') {
        $global:LASTEXITCODE = 1
    } elseif ($args -contains 'scripts.bootstrap_admin' -and $global:AcademiaTestScenario -eq 'opcional-falha') {
        $global:LASTEXITCODE = 10
    } elseif ($args -contains 'port') {
        if ($global:AcademiaTestScenario -eq 'porta-publica') { '0.0.0.0:18081' }
        else { '127.0.0.1:18081' }
    } elseif ($global:AcademiaTestScenario -eq 'up-falha' -and $args -contains 'up') {
        $global:LASTEXITCODE = 1
    }
}
function Read-Host {
    param([string]$Prompt)
    if ($Prompt -like 'Preparar este*' -and $global:AcademiaTestScenario -eq 'cancelado') { return 'n' }
    if ($Prompt -like 'E-mail*') { return 'admin@example.test' }
    if ($Prompt -like 'Nome*') { return 'Admin de teste' }
    's'
}
function Invoke-RestMethod {
    param([switch]$UseBasicParsing, $Uri, $TimeoutSec, $MaximumRedirection)
    Add-Content -LiteralPath $global:AcademiaTestJournal -Encoding UTF8 -Value "health|$Uri"
    if ($global:AcademiaTestScenario -eq 'api-falha') { return @{status = 'erro'} }
    @{status = 'ok'}
}
function Start-Process {
    param($Path)
    Add-Content -LiteralPath $global:AcademiaTestJournal -Encoding UTF8 -Value "browser|$Path"
}
& $Launcher -Acao $Action
exit $LASTEXITCODE
"""


@pytest.fixture
def ambiente(tmp_path: Path) -> Path:
    root = tmp_path / "AcademIA Teste"
    scripts = root / "scripts"
    scripts.mkdir(parents=True)
    shutil.copyfile(
        ROOT / "scripts/academia_compose.ps1", scripts / "academia_compose.ps1"
    )
    shutil.copyfile(
        ROOT / "scripts/academia_instalacao.ps1", scripts / "academia_instalacao.ps1"
    )
    shutil.copyfile(ROOT / ".env.compose.example", root / ".env.compose.example")
    (root / "compose.yaml").touch()
    (root / ".env.compose").touch()
    (root / "harness.ps1").write_text(HARNESS, encoding="utf-8")
    return root


def executar(root: Path, action: str, scenario: str) -> tuple[int, list[str]]:
    assert POWERSHELL is not None
    journal = root / "chamadas.txt"
    result = subprocess.run(
        [
            POWERSHELL,
            "-NoLogo",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(root / "harness.ps1"),
            str(root / "scripts/academia_compose.ps1"),
            action,
            str(journal),
            scenario,
        ],
        capture_output=True,
        timeout=20,
        check=False,
    )
    calls = (
        journal.read_text(encoding="utf-8-sig").splitlines() if journal.exists() else []
    )
    return result.returncode, calls


def test_iniciar_aguarda_docker_e_abre_site_apos_prontidao(ambiente: Path) -> None:
    codigo, chamadas = executar(ambiente, "iniciar", "desktop-fechado")
    assert codigo == 0
    assert chamadas[1] == "desktop|start|--timeout|120"
    assert chamadas[3].split("|") == [
        "--context",
        "desktop-linux",
        "compose",
        "-p",
        "academia-portatil",
        "--env-file",
        str(ambiente / ".env.compose"),
        "-f",
        str(ambiente / "compose.yaml"),
        "up",
        "-d",
        "--no-build",
        "--pull",
        "never",
        "--no-recreate",
        "--wait",
        "--wait-timeout",
        "300",
    ]
    assert chamadas[-2:] == [
        "health|http://127.0.0.1:18081/api/health",
        "browser|http://127.0.0.1:18081",
    ]


def test_encerrar_usa_apenas_o_projeto_selecionado(ambiente: Path) -> None:
    config = {
        "projeto": "academia-demonstracao",
        "compose": str(ambiente / "compose.yaml"),
        "env": str(ambiente / ".env.compose"),
    }
    (ambiente / "iniciador.compose.local.json").write_text(
        json.dumps(config), encoding="utf-8"
    )
    codigo, chamadas = executar(ambiente, "encerrar", "normal")
    assert codigo == 0
    assert chamadas == [
        "--context|desktop-linux|info|--format|{{.OSType}}",
        (
            "--context|desktop-linux|compose|-p|academia-demonstracao"
            f"|--env-file|{config['env']}|-f|{config['compose']}|--profile|simulador|stop"
        ),
    ]


@pytest.mark.parametrize("cenario", ["porta-publica", "api-falha", "up-falha"])
def test_inicio_com_falha_preserva_navegador(ambiente: Path, cenario: str) -> None:
    codigo, chamadas = executar(ambiente, "iniciar", cenario)
    assert codigo != 0
    assert all(not chamada.startswith("browser|") for chamada in chamadas)


def test_encerrar_com_docker_fechado_preserva_desktop(ambiente: Path) -> None:
    codigo, chamadas = executar(ambiente, "encerrar", "desktop-fechado")
    assert codigo != 0
    assert chamadas == ["--context|desktop-linux|info|--format|{{.OSType}}"]


def test_env_ausente_falha_antes_de_acionar_docker(ambiente: Path) -> None:
    (ambiente / ".env.compose").unlink()
    codigo, chamadas = executar(ambiente, "iniciar", "normal")
    assert codigo != 0
    assert chamadas == []


def test_instalacao_nova_cria_credenciais_e_prepara_em_ordem(ambiente: Path) -> None:
    env = ambiente / ".env.compose"
    env.unlink()
    codigo, chamadas = executar(ambiente, "instalar", "normal")
    assert codigo == 0
    senhas = [
        linha.partition("=")[2]
        for linha in env.read_text(encoding="utf-8").splitlines()
        if "_PASSWORD=" in linha
    ]
    assert len(set(senhas)) == 3
    assert all(
        len(senha) == 48 and all(c in "0123456789abcdef" for c in senha)
        for senha in senhas
    )
    etapas = [
        "config|--quiet",
        "build|frontend|backend",
        "up|-d|--wait|--wait-timeout|180|db",
        "alembic|-c|../database/alembic.ini|upgrade|head",
        "scripts.bootstrap_admin|--catalogo|--rag",
        "up|-d|--no-build|--wait|--wait-timeout|300",
    ]
    assert [etapa for c in chamadas for etapa in etapas if c.endswith(etapa)] == etapas
    assert chamadas[-2:] == [
        "health|http://127.0.0.1:18081/api/health",
        "browser|http://127.0.0.1:18081",
    ]


def test_retentativa_preserva_o_ambiente_e_interrompe_se_migration_falha(
    ambiente: Path,
) -> None:
    env = ambiente / ".env.compose"
    original = b"# valores privados preservados\r\n"
    env.write_bytes(original)
    codigo, chamadas = executar(ambiente, "instalar", "migration-falha")
    assert codigo != 0
    assert env.read_bytes() == original
    assert chamadas[-1].endswith("upgrade|head")
    assert all("scripts.bootstrap_admin" not in c for c in chamadas)


@pytest.mark.parametrize("cenario", ["cancelado", "volumes-existentes"])
def test_instalacao_recusada_preserva_o_disco(ambiente: Path, cenario: str) -> None:
    env = ambiente / ".env.compose"
    env.unlink()
    codigo, chamadas = executar(ambiente, "instalar", cenario)
    assert codigo != 0
    assert not env.exists()
    assert all("|build|" not in c for c in chamadas)


def test_instalacao_preserva_servicos_em_uso(ambiente: Path) -> None:
    codigo, chamadas = executar(ambiente, "instalar", "em-uso")
    assert codigo != 0
    assert chamadas[-1].endswith("ps|--status|running|-q|backend")
    assert all("|build|" not in c for c in chamadas)


def test_instalador_preserva_copia_externa(ambiente: Path) -> None:
    config = {
        "projeto": "academia-externa",
        "compose": str(ambiente.parent / "outra-copia" / "compose.yaml"),
        "env": str(ambiente / ".env.compose"),
    }
    (ambiente / "iniciador.compose.local.json").write_text(
        json.dumps(config), encoding="utf-8"
    )
    codigo, chamadas = executar(ambiente, "instalar", "normal")
    assert codigo != 0
    assert chamadas == []


def test_falha_em_opcao_preserva_o_primeiro_acesso(ambiente: Path) -> None:
    codigo, chamadas = executar(ambiente, "instalar", "opcional-falha")
    assert codigo == 0
    assert chamadas[-1] == "browser|http://127.0.0.1:18081"
