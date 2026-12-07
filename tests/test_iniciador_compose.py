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
    } elseif ($args -contains 'port') {
        if ($global:AcademiaTestScenario -eq 'porta-publica') { '0.0.0.0:18081' }
        else { '127.0.0.1:18081' }
    } elseif ($global:AcademiaTestScenario -eq 'up-falha' -and $args -contains 'up') {
        $global:LASTEXITCODE = 1
    }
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
