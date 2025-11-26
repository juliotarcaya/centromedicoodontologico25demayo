"""
Servicio para carga y gestión de archivos (imágenes, documentos)
"""
import os
import uuid
from typing import Optional, Tuple
from datetime import datetime
from fastapi import UploadFile, HTTPException, status
from pathlib import Path


class FileUploadService:
    """Servicio para gestión de archivos"""

    def __init__(self, base_upload_dir: str = "static/uploads"):
        self.base_upload_dir = base_upload_dir
        self.allowed_image_extensions = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff"}
        self.allowed_doc_extensions = {".pdf", ".doc", ".docx"}
        self.max_file_size = 10 * 1024 * 1024  # 10 MB

    def _ensure_dir_exists(self, directory: str):
        """Asegurar que el directorio existe"""
        Path(directory).mkdir(parents=True, exist_ok=True)

    def _get_file_extension(self, filename: str) -> str:
        """Obtener extensión del archivo"""
        return Path(filename).suffix.lower()

    def _generate_unique_filename(self, original_filename: str) -> str:
        """Generar nombre único para el archivo"""
        ext = self._get_file_extension(original_filename)
        unique_name = f"{uuid.uuid4().hex}{ext}"
        return unique_name

    def _validate_file_size(self, file: UploadFile):
        """Validar tamaño del archivo"""
        file.file.seek(0, 2)  # Ir al final del archivo
        file_size = file.file.tell()  # Obtener posición (tamaño)
        file.file.seek(0)  # Volver al inicio

        if file_size > self.max_file_size:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Archivo demasiado grande. Máximo: {self.max_file_size / 1024 / 1024}MB"
            )

    def _validate_file_type(self, filename: str, tipo: str):
        """Validar tipo de archivo"""
        ext = self._get_file_extension(filename)

        if tipo in ["radiografia", "fotografia", "tomografia", "imagen"]:
            if ext not in self.allowed_image_extensions:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Tipo de imagen no permitido. Extensiones válidas: {self.allowed_image_extensions}"
                )
        elif tipo == "documento":
            if ext not in self.allowed_doc_extensions:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Tipo de documento no permitido. Extensiones válidas: {self.allowed_doc_extensions}"
                )

    def _get_upload_subdir(self, tipo: str) -> str:
        """Obtener subdirectorio según tipo de archivo"""
        subdirs = {
            "radiografia": "radiografias",
            "fotografia": "fotografias",
            "tomografia": "tomografias",
            "documento": "documentos",
            "imagen": "imagenes",
        }
        return subdirs.get(tipo, "otros")

    async def save_file(
        self,
        file: UploadFile,
        tipo: str,
        paciente_id: Optional[int] = None
    ) -> Tuple[str, dict]:
        """
        Guardar archivo en el sistema de archivos

        Args:
            file: Archivo a guardar
            tipo: Tipo de archivo (radiografia, fotografia, etc.)
            paciente_id: ID del paciente (opcional, para organizar por paciente)

        Returns:
            Tuple con la URL del archivo y metadata
        """
        # Validaciones
        self._validate_file_size(file)
        self._validate_file_type(file.filename, tipo)

        # Generar ruta
        subdir = self._get_upload_subdir(tipo)

        if paciente_id:
            upload_dir = os.path.join(self.base_upload_dir, subdir, str(paciente_id))
        else:
            upload_dir = os.path.join(self.base_upload_dir, subdir)

        self._ensure_dir_exists(upload_dir)

        # Generar nombre único
        unique_filename = self._generate_unique_filename(file.filename)
        file_path = os.path.join(upload_dir, unique_filename)

        # Guardar archivo
        try:
            contents = await file.read()
            with open(file_path, "wb") as f:
                f.write(contents)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al guardar archivo: {str(e)}"
            )
        finally:
            await file.close()

        # Metadata
        metadata = {
            "nombre_original": file.filename,
            "tamanio": len(contents),
            "mime_type": file.content_type,
            "fecha_subida": datetime.now().isoformat()
        }

        # URL relativa (para devolver al frontend)
        file_url = file_path.replace("\\", "/")

        return file_url, metadata

    def delete_file(self, file_path: str) -> bool:
        """Eliminar archivo del sistema"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False

    def get_file_url(self, file_path: str) -> str:
        """Obtener URL pública del archivo"""
        # Convertir path del sistema a URL
        return file_path.replace("\\", "/")
