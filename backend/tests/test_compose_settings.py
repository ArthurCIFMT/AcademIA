import pytest
from pydantic import ValidationError

from app.modules.access.biometrics.provider import CompreFaceSettings
from app.modules.access.integrations.turnstile.contracts import AccessSettings
from app.modules.notifications.email import SmtpSettings


def test_compose_mailpit_is_an_explicit_fixed_destination() -> None:
    assert SmtpSettings(compose_local=True, host="mailpit").port == 1025
    assert SmtpSettings(host="::1", port=2025).port == 2025
    with pytest.raises(ValidationError):
        SmtpSettings(host="mailpit")
    with pytest.raises(ValidationError):
        SmtpSettings(compose_local=True, host="mailpit", port=25)


def test_compose_face_keys_target_only_the_dedicated_service() -> None:
    keys = {
        "detection_key": "synthetic-detection",
        "recognition_key": "synthetic-recognition",
    }
    assert CompreFaceSettings(compose_local=True).url is None
    assert (
        str(CompreFaceSettings.model_validate({"compose_local": True, **keys}).url)
        == "http://compreface-fe/"
    )
    for url, compose in (
        ("http://compreface-fe", False),
        ("http://compreface-fe:8080", True),
        ("http://compreface-fe/path", True),
        ("https://other.example.test", True),
    ):
        with pytest.raises(ValidationError):
            CompreFaceSettings.model_validate(
                {"compose_local": compose, "url": url, **keys}
            )
    assert CompreFaceSettings.model_validate(
        {"url": "http://127.0.0.1:18080", **keys}
    ).url


def test_compose_legacy_command_target_stays_in_its_dedicated_network() -> None:
    assert AccessSettings().turnstile_url == "http://127.0.0.1:8011"
    endpoint = "http://turnstile:8011"
    assert (
        AccessSettings(
            turnstile_compose_local=True, turnstile_url=endpoint
        ).turnstile_url
        == endpoint
    )
    with pytest.raises(ValidationError):
        AccessSettings(turnstile_url=endpoint)
    with pytest.raises(ValidationError):
        AccessSettings(turnstile_compose_local=True, turnstile_url=endpoint + "/other")
