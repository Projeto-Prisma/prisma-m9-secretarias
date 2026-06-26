from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/secretarias", tags=["secretarias"])


@router.get("/", response_model=list[schemas.SecretariaResponse])
def listar(db: Session = Depends(get_db)):
    return db.query(models.Secretaria).filter(models.Secretaria.ativo == True).all()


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


@router.post("/", response_model=schemas.SecretariaResponse, status_code=status.HTTP_201_CREATED)
def criar(payload: schemas.SecretariaCreate, db: Session = Depends(get_db)):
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
    for campo, valor in payload.model_dump(exclude_unset=True).items():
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
