# Diagrama UML - Proceso de Creación de Historia Clínica y Episodios

## Diagrama de Secuencia: Creación de Episodio

```plantuml
@startuml
!theme plain
skinparam backgroundColor #FFFFFF
skinparam sequenceMessageAlign center
skinparam BoxPadding 10

title Proceso de Creación de Episodio en Historia Clínica

actor Usuario
participant "Frontend\n(historia_clinica.html)" as Frontend
participant "API Router\n(historias_clinicas.py)" as Router
participant "EpisodioService" as Service
participant "EpisodioRepository" as Repo
database "Base de Datos" as DB

== Inicialización ==
Usuario -> Frontend: Visita página de\nHistoria Clínica
Frontend -> Router: GET /api/historias-clinicas/paciente/{id}
Router -> Service: get_historia_completa()
Service -> DB: SELECT historia_clinica\nWITH episodios
DB --> Service: Historia Clínica + Episodios
Service --> Router: Historia completa
Router --> Frontend: JSON con historia\ny episodios ordenados
Frontend -> Frontend: Renderizar Timeline

== Creación de Nuevo Episodio ==
Usuario -> Frontend: Click en\n"+ Nueva Evaluación"
Frontend -> Frontend: Validar que existe\nhistoria.id

Frontend -> Router: POST /api/historias-clinicas/episodios\n{\n  historia_id: X,\n  motivo: "Nueva evaluación"\n}
note right
  Headers:
  - Authorization: Bearer {token}
  - Content-Type: application/json
end note

Router -> Router: Validar autenticación\n(get_current_user)

alt Autenticación exitosa
    Router -> Service: crear_episodio(\n  historia_id,\n  consultorio_id=None,\n  profesional_id=None,\n  motivo\n)

    Service -> DB: SELECT historia_clinica\nWHERE id = historia_id

    alt Historia existe
        DB --> Service: Historia Clínica

        Service -> Repo: create({\n  historia_id,\n  consultorio_id,\n  profesional_id,\n  motivo,\n  estado: "activo"\n})

        Repo -> DB: INSERT INTO episodios\n(historia_id, motivo, estado, fecha)

        alt Inserción exitosa
            DB --> Repo: Episodio creado (ID)
            Repo --> Service: Episodio
            Service -> DB: COMMIT
            Service -> DB: REFRESH episodio
            Service --> Router: Episodio Response
            Router --> Frontend: HTTP 201\n{\n  id,\n  historia_id,\n  fecha,\n  motivo,\n  estado: "activo"\n}

            Frontend -> Frontend: console.log("✓ Episodio creado")
            Frontend -> Usuario: Redirigir a\n/historias/episodio/{id}/evaluacion

        else Error de integridad (FK)
            DB --> Repo: IntegrityError
            Repo --> Service: Exception
            Service -> DB: ROLLBACK
            Service --> Router: HTTP 400\n"Error de integridad en BD"
            Router --> Frontend: Error JSON
            Frontend -> Usuario: Alert con mensaje de error
        end

    else Historia no existe
        DB --> Service: NULL
        Service --> Router: HTTP 404\n"Historia clínica no encontrada"
        Router --> Frontend: Error JSON
        Frontend -> Usuario: Alert:\n"Historia clínica no encontrada"
    end

else Autenticación fallida
    Router --> Frontend: HTTP 401 Unauthorized
    Frontend -> Usuario: Redirigir a login
end

@enduml
```

## Diagrama de Clases: Modelos del Sistema

```plantuml
@startuml
!theme plain

title Modelo de Datos - Historia Clínica

class Paciente {
  +id: int
  +nombre: str
  +apellido: str
  +dni: str
  +fecha_nacimiento: date
  +email: str
  +telefono: str
  +activo: bool
  --
  +historia_clinica: HistoriaClinica
}

class HistoriaClinica {
  +id: int
  +paciente_id: int FK
  +notas: text
  +creado_en: datetime
  --
  +episodios: List[Episodio]
  +paciente: Paciente
}

class Episodio {
  +id: int
  +historia_id: int FK
  +consultorio_id: int FK (nullable)
  +profesional_id: int FK (nullable)
  +fecha: datetime
  +motivo: text
  +estado: str ["activo", "completado", "cancelado"]
  +actualizado_en: datetime
  +actualizado_por: int
  --
  +historia: HistoriaClinica
  +consultorio: Consultorio
  +profesional: Profesional
  +evaluacion: Evaluacion
  +anexos: List[Anexo]
  +diagnosticos: List[EpisodioDiagnostico]
  +procedimientos: List[EpisodioProcedimiento]
  --
  +esta_cerrado(): bool
}

class Evaluacion {
  +id: int
  +episodio_id: int FK
  +anamnesis: JSON
  +examen_clinico: JSON
  +signos_vitales: JSON
  +notas: text
  +creado_en: datetime
  +actualizado_en: datetime
  --
  +episodio: Episodio
  +odontograma: Odontograma
}

class Odontograma {
  +id: int
  +evaluacion_id: int FK
  +esquema: str ["FDI", "Universal", "Palmer"]
  +notas: text
  +creado_en: datetime
  --
  +evaluacion: Evaluacion
  +piezas: List[OdontogramaPieza]
}

class OdontogramaPieza {
  +id: int
  +odontograma_id: int FK
  +pieza_codigo: str
  +estado: str ["sano", "afectado", "tratado", "ausente"]
  +caras: str (JSON)
  +observaciones: text
  --
  +odontograma: Odontograma
}

class Anexo {
  +id: int
  +episodio_id: int FK
  +tipo: str ["radiografia", "fotografia", "tomografia", "documento"]
  +archivo_url: str
  +meta_data: JSON
  +creado_en: datetime
  --
  +episodio: Episodio
}

class EpisodioDiagnostico {
  +id: int
  +episodio_id: int FK
  +diagnostico_codigo: str FK
  +pieza_codigo: str (nullable)
  +severidad: str ["leve", "moderado", "severo"]
  +notas: text
  +creado_en: datetime
  --
  +episodio: Episodio
  +diagnostico_catalogo: DiagnosticoCatalogo
}

class DiagnosticoCatalogo {
  +id: int
  +codigo: str (unique)
  +nombre: str
  +descripcion: text
  +categoria: str
  +activo: bool
  --
  +episodio_diagnosticos: List[EpisodioDiagnostico]
}

class EpisodioProcedimiento {
  +id: int
  +episodio_id: int FK
  +procedimiento_codigo: str FK
  +pieza_codigo: str (nullable)
  +cantidad: int
  +estado: str ["pendiente", "en_proceso", "completado", "cancelado"]
  +precio: decimal
  +notas: text
  +creado_en: datetime
  --
  +episodio: Episodio
  +procedimiento_catalogo: ProcedimientoCatalogo
}

class ProcedimientoCatalogo {
  +id: int
  +codigo: str (unique)
  +nombre: str
  +descripcion: text
  +categoria: str
  +precio_base: decimal
  +activo: bool
  --
  +episodio_procedimientos: List[EpisodioProcedimiento]
}

class Consultorio {
  +id: int
  +nombre: str
  +activo: bool
  --
  +episodios: List[Episodio]
}

class Profesional {
  +id: int
  +nombre: str
  +apellido: str
  +matricula: str
  +especialidad: str
  +activo: bool
  --
  +episodios: List[Episodio]
}

' Relaciones
Paciente "1" -- "1" HistoriaClinica
HistoriaClinica "1" -- "*" Episodio
Episodio "1" -- "0..1" Evaluacion
Episodio "1" -- "*" Anexo
Episodio "1" -- "*" EpisodioDiagnostico
Episodio "1" -- "*" EpisodioProcedimiento
Episodio "*" -- "0..1" Consultorio
Episodio "*" -- "0..1" Profesional
Evaluacion "1" -- "0..1" Odontograma
Odontograma "1" -- "*" OdontogramaPieza
EpisodioDiagnostico "*" -- "1" DiagnosticoCatalogo
EpisodioProcedimiento "*" -- "1" ProcedimientoCatalogo

@enduml
```

## Diagrama de Actividades: Flujo de Creación

```plantuml
@startuml
!theme plain

title Flujo de Actividad - Crear Nueva Evaluación

start

:Usuario accede a Historia Clínica del paciente;

:Sistema carga historia clínica
con todos los episodios existentes;

:Sistema renderiza Timeline
de evaluaciones;

:Usuario hace clic en
"+ Nueva Evaluación";

if (¿Historia clínica cargada?) then (no)
  :Mostrar error:
  "No se pudo cargar la información";
  stop
else (sí)
  :Construir petición JSON con
  historia_id y motivo;

  :Enviar POST a
  /api/historias-clinicas/episodios;

  if (¿Autenticación válida?) then (no)
    :HTTP 401 Unauthorized;
    :Redirigir a login;
    stop
  else (sí)

    if (¿Historia existe en BD?) then (no)
      :HTTP 404 Not Found;
      :Mostrar error al usuario;
      stop
    else (sí)

      if (¿Consultorio válido?) then (no, si se proporciona)
        :HTTP 404 Not Found;
        :Error: "Consultorio no encontrado";
        stop
      else (sí o no se proporciona)

        if (¿Profesional válido?) then (no, si se proporciona)
          :HTTP 404 Not Found;
          :Error: "Profesional no encontrado";
          stop
        else (sí o no se proporciona)

          :Crear episodio en BD con
          estado = "activo";

          if (¿Inserción exitosa?) then (no)
            :ROLLBACK;
            :HTTP 500 Internal Error;
            :Mostrar error detallado;
            stop
          else (sí)
            :COMMIT;
            :REFRESH episodio;
            :HTTP 201 Created;
            :Retornar episodio creado;

            :Frontend recibe episodio;
            :Log en consola: "✓ Episodio creado";
            :Redirigir a formulario de evaluación
            /historias/episodio/{id}/evaluacion;

            stop
          endif
        endif
      endif
    endif
  endif
endif

@enduml
```

## Diagrama de Estados: Ciclo de Vida del Episodio

```plantuml
@startuml
!theme plain

title Estados del Episodio Clínico

[*] --> Activo : Crear episodio

Activo : episodio en curso
Activo : permite agregar datos
Activo : color: verde

Activo --> Completado : Finalizar atención
Activo --> Cancelado : Cancelar episodio

Completado : episodio finalizado
Completado : no permite edición
Completado : color: azul
Completado --> [*]

Cancelado : episodio cancelado
Cancelado : no permite edición
Cancelado : color: rojo
Cancelado --> [*]

note right of Activo
  Cuando se crea un episodio,
  automáticamente inicia en
  estado "activo"
end note

note right of Completado
  Un episodio completado
  mantiene todos los datos
  pero ya no se puede modificar
end note

@enduml
```

## Arquitectura de Capas

```plantuml
@startuml
!theme plain

package "Capa de Presentación" {
  [historia_clinica.html]
  [Alpine.js]
  [Tailwind CSS]
}

package "Capa de API" {
  [FastAPI Router\nhistorias_clinicas.py]
  [Auth Middleware]
  [Schemas Pydantic]
}

package "Capa de Negocio" {
  [HistoriaClinicaService]
  [EpisodioService]
  [EvaluacionService]
  [DiagnosticoService]
  [ProcedimientoService]
}

package "Capa de Datos" {
  [HistoriaClinicaRepository]
  [EpisodioRepository]
  [EvaluacionRepository]
  [BaseRepository]
}

package "Capa de Persistencia" {
  database "PostgreSQL/MySQL" as DB {
    [historias_clinicas]
    [episodios]
    [evaluaciones]
    [diagnosticos]
    [procedimientos]
  }
}

[historia_clinica.html] --> [FastAPI Router\nhistorias_clinicas.py] : HTTP/JSON
[Alpine.js] --> [historia_clinica.html]
[Tailwind CSS] --> [historia_clinica.html]

[FastAPI Router\nhistorias_clinicas.py] --> [Auth Middleware]
[FastAPI Router\nhistorias_clinicas.py] --> [Schemas Pydantic]
[FastAPI Router\nhistorias_clinicas.py] --> [EpisodioService]
[FastAPI Router\nhistorias_clinicas.py] --> [HistoriaClinicaService]

[EpisodioService] --> [EpisodioRepository]
[HistoriaClinicaService] --> [HistoriaClinicaRepository]
[EvaluacionService] --> [EvaluacionRepository]

[EpisodioRepository] --> [BaseRepository]
[HistoriaClinicaRepository] --> [BaseRepository]
[EvaluacionRepository] --> [BaseRepository]

[BaseRepository] --> DB

@enduml
```

---

## Notas Técnicas

### Flujo de Creación de Episodio

1. **Frontend**: Usuario hace clic en "+ Nueva Evaluación"
2. **Validación**: Se verifica que existe `historia.id`
3. **Petición HTTP**: POST a `/api/historias-clinicas/episodios`
4. **Autenticación**: Middleware valida token JWT
5. **Validación de Datos**: Pydantic valida el schema `EpisodioCreate`
6. **Servicio**: `EpisodioService.crear_episodio()` ejecuta lógica de negocio:
   - Valida existencia de historia clínica
   - Valida consultorio (si se proporciona)
   - Valida profesional (si se proporciona)
   - Crea episodio con estado "activo"
7. **Repository**: `EpisodioRepository.create()` inserta en BD
8. **Transacción**: Commit o Rollback según resultado
9. **Respuesta**: HTTP 201 con datos del episodio creado
10. **Redirección**: Frontend navega a formulario de evaluación

### Estados del Episodio

- **activo**: Episodio en curso, permite edición (verde, con animación de pulso)
- **completado**: Episodio finalizado, solo lectura (azul)
- **cancelado**: Episodio cancelado, solo lectura (rojo)

### Validaciones Implementadas

✅ Existencia de historia clínica
✅ Existencia de consultorio (si se proporciona)
✅ Existencia de profesional (si se proporciona)
✅ Integridad referencial (foreign keys)
✅ Autenticación del usuario
✅ Manejo de excepciones con rollback

### Mejoras Aplicadas

✅ Manejo de errores mejorado con try-catch
✅ Logs detallados en consola del navegador
✅ Mensajes de error descriptivos al usuario
✅ Validación de foreign keys antes de insertar
✅ Transacciones con rollback automático en caso de error
✅ Stack traces en servidor para debugging

---

**Fecha de creación:** 2025-11-26
**Versión:** 1.0
**Sistema:** Historias Clínicas Odontológicas
