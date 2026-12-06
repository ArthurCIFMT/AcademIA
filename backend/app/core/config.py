from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, StringConstraints
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(hide_input_in_errors=True)

    app_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)] = (
        Field(validation_alias="ACADEMIA_APP_NAME")
    )
    profile_photos_dir: Path = Field(
        default=Path(__file__).resolve().parents[2] / "data" / "profile-photos",
        validation_alias="ACADEMIA_PROFILE_PHOTOS_DIR",
    )
    billing_overdue_policy: Literal["SOMENTE_INFORMATIVA"] = Field(
        default="SOMENTE_INFORMATIVA", validation_alias="ACADEMIA_INADIMPLENCIA"
    )
