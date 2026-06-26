import uuid
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSON, UUID

from app.database import Base


class Secretaria(Base):
    __tablename__ = "secretarias"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nome = Column(String, nullable=False)
    sigla = Column(String, nullable=False, unique=True)
    categorias = Column(ARRAY(Text), nullable=False, default=list)
    contatos = Column(JSON, nullable=False, default=dict)
    ativo = Column(Boolean, nullable=False, default=True)
    criado_em = Column(DateTime, nullable=False, default=datetime.utcnow)
    atualizado_em = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
