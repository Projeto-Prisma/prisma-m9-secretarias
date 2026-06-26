from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel


class SecretariaBase(BaseModel):
    nome: str
    sigla: str
    categorias: list[str]
    contatos: dict[str, Any]


class SecretariaCreate(SecretariaBase):
    pass


class SecretariaUpdate(BaseModel):
    nome: str | None = None
    sigla: str | None = None
    categorias: list[str] | None = None
    contatos: dict[str, Any] | None = None


class SecretariaResponse(SecretariaBase):
    id: UUID
    ativo: bool
    criado_em: datetime
    atualizado_em: datetime

    model_config = {"from_attributes": True}
