from sqlalchemy.orm import Session
from typing import Optional, List
from app.repositories.paciente_repository import PacienteRepository
from app.models.paciente import Paciente
from app.models.historia_clinica import HistoriaClinica
from app.infrastructure.audit import log_action
from fastapi import Request, HTTPException, status


class PacienteService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = PacienteRepository(db)

    def crear_paciente(
        self,
        datos: dict,
        usuario_id: int,
        request: Request = None
    ) -> Paciente:
        # Verificar duplicado
        existente = self.repository.get_by_documento(
            datos.get("tipo_documento"),
            datos.get("numero_documento")
        )
        if existente:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya existe un paciente con ese documento"
            )

        # Crear paciente
        paciente = self.repository.create(datos)

        # Crear historia clínica automáticamente
        historia = HistoriaClinica(
            paciente_id=paciente.id,
            numero_historia=f"HC-{paciente.id:06d}"
        )
        self.db.add(historia)

        # Auditoría
        log_action(
            db=self.db,
            usuario_id=usuario_id,
            accion="CREATE",
            entidad="paciente",
            entidad_id=paciente.id,
            datos_nuevos=datos,
            request=request
        )

        self.repository.commit()
        return paciente

    def obtener_paciente(self, id: int) -> Optional[Paciente]:
        paciente = self.repository.get_with_historia(id)
        if not paciente:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Paciente no encontrado"
            )
        return paciente

    def actualizar_paciente(
        self,
        id: int,
        datos: dict,
        usuario_id: int,
        request: Request = None
    ) -> Paciente:
        paciente = self.repository.get_by_id(id)
        if not paciente or not paciente.activo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Paciente no encontrado"
            )

        datos_anteriores = {
            "nombres": paciente.nombres,
            "apellidos": paciente.apellidos,
            "email": paciente.email
        }

        paciente = self.repository.update(id, datos)

        log_action(
            db=self.db,
            usuario_id=usuario_id,
            accion="UPDATE",
            entidad="paciente",
            entidad_id=id,
            datos_anteriores=datos_anteriores,
            datos_nuevos=datos,
            request=request
        )

        self.repository.commit()
        return paciente

    def eliminar_paciente(
        self,
        id: int,
        usuario_id: int,
        request: Request = None
    ) -> bool:
        paciente = self.repository.get_by_id(id)
        if not paciente:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Paciente no encontrado"
            )

        self.repository.soft_delete(id)

        log_action(
            db=self.db,
            usuario_id=usuario_id,
            accion="DELETE",
            entidad="paciente",
            entidad_id=id,
            request=request
        )

        self.repository.commit()
        return True

    def buscar_pacientes(self, query: str, skip: int = 0, limit: int = 20) -> List[Paciente]:
        return self.repository.search(query, skip, limit)

    def listar_pacientes(self, skip: int = 0, limit: int = 100) -> tuple[List[Paciente], int]:
        pacientes = self.repository.get_activos(skip, limit)
        total = self.repository.count_activos()
        return pacientes, total
