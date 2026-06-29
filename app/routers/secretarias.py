from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/secretarias", tags=["secretarias"])


def _verificar_unicidade(
    db: Session,
    nome: str | None,
    sigla: str | None,
    excluir_id: UUID | None = None,
) -> None:
    """Garante que nome e sigla sejam únicos entre secretarias ativas."""
    base = db.query(models.Secretaria).filter(models.Secretaria.ativo == True)
    if excluir_id is not None:
        base = base.filter(models.Secretaria.id != excluir_id)

    if nome and base.filter(models.Secretaria.nome.ilike(nome)).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f'Já existe uma secretaria ativa com o nome "{nome}"',
        )
    if sigla and base.filter(models.Secretaria.sigla.ilike(sigla)).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f'Já existe uma secretaria ativa com a sigla "{sigla.upper()}"',
        )


def _verificar_categorias_duplicadas(
    db: Session,
    categorias: list[str],
    excluir_id: UUID | None = None,
) -> None:
    """
    Garante que nenhuma categoria em `categorias` já pertença a outra
    secretaria ativa. Ignora a própria secretaria quando `excluir_id` é
    fornecido (fluxo de edição).
    """
    conflitos: list[str] = []
    for categoria in categorias:
        query = (
            db.query(models.Secretaria)
            .filter(
                models.Secretaria.ativo == True,
                models.Secretaria.categorias.contains([categoria]),
            )
        )
        if excluir_id is not None:
            query = query.filter(models.Secretaria.id != excluir_id)
        dono = query.first()
        if dono:
            conflitos.append(f'"{categoria}" já pertence a {dono.nome} ({dono.sigla})')

    if conflitos:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Conflito de categorias: " + "; ".join(conflitos),
        )


@router.get("", response_model=list[schemas.SecretariaResponse])
def listar(
    area: str | None = None,
    categoria: str | None = None,
    sigla: str | None = None,
    db: Session = Depends(get_db),
):
    """
    Lista secretarias ativas. Aceita filtros opcionais por query param:
      ?area=<area_responsavel>    — busca na coluna categorias (mesmo campo)
      ?categoria=<categoria>      — idem (alias de area, para compatibilidade)
      ?sigla=<sigla>
    """
    q = db.query(models.Secretaria).filter(models.Secretaria.ativo == True)
    termo = area or categoria
    if termo:
        q = q.filter(models.Secretaria.categorias.contains([termo]))
    if sigla:
        q = q.filter(models.Secretaria.sigla.ilike(sigla))
    return q.all()


@router.get("/categoria/{categoria}", response_model=list[schemas.SecretariaResponse])
def listar_por_categoria(categoria: str, db: Session = Depends(get_db)):
    return (
        db.query(models.Secretaria)
        .filter(models.Secretaria.ativo == True, models.Secretaria.categorias.contains([categoria]))
        .all()
    )


@router.get("/{id}", response_model=schemas.SecretariaResponse)
def buscar(id: UUID, db: Session = Depends(get_db)):
    secretaria = db.query(models.Secretaria).filter(models.Secretaria.id == id).first()
    if not secretaria:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Secretaria não encontrada")
    return secretaria


@router.post("", response_model=schemas.SecretariaResponse, status_code=status.HTTP_201_CREATED)
def criar(payload: schemas.SecretariaCreate, db: Session = Depends(get_db)):
    _verificar_unicidade(db, payload.nome, payload.sigla)
    _verificar_categorias_duplicadas(db, payload.categorias)
    secretaria = models.Secretaria(**payload.model_dump())
    db.add(secretaria)
    db.commit()
    db.refresh(secretaria)
    return secretaria


@router.put("/{id}", response_model=schemas.SecretariaResponse)
def atualizar(id: UUID, payload: schemas.SecretariaUpdate, db: Session = Depends(get_db)):
    secretaria = db.query(models.Secretaria).filter(models.Secretaria.id == id).first()
    if not secretaria:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Secretaria não encontrada")

    dados = payload.model_dump(exclude_unset=True)
    _verificar_unicidade(db, dados.get("nome"), dados.get("sigla"), excluir_id=id)
    novas_categorias = dados.get("categorias")
    if novas_categorias is not None:
        _verificar_categorias_duplicadas(db, novas_categorias, excluir_id=id)

    for campo, valor in dados.items():
        setattr(secretaria, campo, valor)
    db.commit()
    db.refresh(secretaria)
    return secretaria


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def desativar(id: UUID, db: Session = Depends(get_db)):
    secretaria = db.query(models.Secretaria).filter(models.Secretaria.id == id).first()
    if not secretaria:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Secretaria não encontrada")
    secretaria.ativo = False
    db.commit()
