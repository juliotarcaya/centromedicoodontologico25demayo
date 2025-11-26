"""
Schemas mejorados para evaluaciones clínicas odontológicas
Alineados con normativa argentina (Res. 1995/2007)
"""
from typing import Optional, List, Dict
from datetime import date, datetime
from pydantic import BaseModel, Field, field_validator, model_validator, computed_field
import re

# ============ ANAMNESIS ============

class AntecedenteMedico(BaseModel):
    """Antecedente médico estructurado"""
    enfermedad: str = Field(..., min_length=1, max_length=200)
    fecha_diagnostico: Optional[date] = None
    tratamiento_actual: bool = False
    observaciones: Optional[str] = Field(None, max_length=500)

class Alergia(BaseModel):
    """Alergia estructurada"""
    sustancia: str = Field(..., min_length=1, max_length=100)
    tipo: str = Field("medicamento", description="medicamento|alimento|latex|otro")
    severidad: str = Field("leve", description="leve|moderada|severa")
    reaccion: Optional[str] = Field(None, max_length=200)

    @field_validator('tipo')
    @classmethod
    def validar_tipo(cls, v):
        validos = ['medicamento', 'alimento', 'latex', 'otro']
        if v not in validos:
            raise ValueError(f'Tipo debe ser: {validos}')
        return v

    @field_validator('severidad')
    @classmethod
    def validar_severidad(cls, v):
        validos = ['leve', 'moderada', 'severa']
        if v not in validos:
            raise ValueError(f'Severidad debe ser: {validos}')
        return v

class MedicacionActual(BaseModel):
    """Medicación actual"""
    nombre: str = Field(..., min_length=1, max_length=200)
    dosis: Optional[str] = Field(None, max_length=100)
    frecuencia: Optional[str] = Field(None, max_length=100)
    motivo: Optional[str] = Field(None, max_length=200)

class CirugiaPrevias(BaseModel):
    """Cirugías previas"""
    tipo: str = Field(..., min_length=1, max_length=200)
    fecha: Optional[date] = None
    complicaciones: bool = False
    observaciones: Optional[str] = Field(None, max_length=500)

class Habitos(BaseModel):
    """Hábitos del paciente"""
    tabaco: bool = False
    tabaco_cantidad: Optional[str] = None
    tabaco_anos: Optional[int] = Field(None, ge=0, le=100)
    alcohol: bool = False
    alcohol_frecuencia: Optional[str] = None
    bruxismo: bool = False
    bruxismo_tipo: Optional[str] = None
    higiene_oral: str = Field("regular", description="buena|regular|deficiente")
    frecuencia_cepillado: Optional[int] = Field(None, ge=0, le=10)
    uso_hilo_dental: bool = False
    uso_enjuague: bool = False

    @field_validator('higiene_oral')
    @classmethod
    def validar_higiene(cls, v):
        validos = ['buena', 'regular', 'deficiente']
        if v not in validos:
            raise ValueError(f'Higiene debe ser: {validos}')
        return v

class HistoriaDental(BaseModel):
    """Historia dental específica (requerimiento argentino)"""
    ultima_visita_odontologica: Optional[date] = None
    frecuencia_visitas: Optional[str] = None
    tratamientos_previos: List[str] = Field(default_factory=list)
    experiencia_previa_negativa: bool = False
    detalles_experiencia: Optional[str] = Field(None, max_length=500)

class AnamnesisMejorada(BaseModel):
    """Anamnesis completa alineada con normativa argentina"""
    motivo_consulta: str = Field(..., min_length=3, max_length=500)
    enfermedad_actual: Optional[str] = Field(None, max_length=2000)
    antecedentes_medicos: List[AntecedenteMedico] = Field(default_factory=list)
    antecedentes_familiares: Optional[str] = Field(None, max_length=1000)
    tiene_alergias: bool = False
    alergias: List[Alergia] = Field(default_factory=list)
    medicacion_actual: List[MedicacionActual] = Field(default_factory=list)
    cirugias_previas: List[CirugiaPrevias] = Field(default_factory=list)
    habitos: Habitos = Field(default_factory=Habitos)
    historia_dental: HistoriaDental = Field(default_factory=HistoriaDental)
    embarazada: Optional[bool] = None
    lactancia: Optional[bool] = None
    semanas_gestacion: Optional[int] = Field(None, ge=1, le=42)
    observaciones_generales: Optional[str] = Field(None, max_length=2000)

    @field_validator('alergias')
    @classmethod
    def validar_alergias_consistencia(cls, v, info):
        tiene_alergias = info.data.get('tiene_alergias', False)
        if tiene_alergias and len(v) == 0:
            raise ValueError('Si tiene alergias, debe especificar al menos una')
        return v

# ============ EXAMEN CLÍNICO ============

class ExamenExtraoral(BaseModel):
    """Examen extraoral"""
    simetria_facial: str = Field("normal", description="normal|asimetrica")
    ganglios_linfaticos: str = Field("normales")
    atm_derecha: str = Field("normal")
    atm_izquierda: str = Field("normal")
    apertura_bucal: Optional[int] = Field(None, ge=20, le=70)
    observaciones: Optional[str] = Field(None, max_length=500)

class ExamenIntraoral(BaseModel):
    """Examen intraoral"""
    mucosa_yugal: str = Field("normal")
    lengua: str = Field("normal")
    paladar: str = Field("normal")
    piso_boca: str = Field("normal")
    saliva: str = Field("normal")
    observaciones: Optional[str] = Field(None, max_length=500)

class ExamenTejidosBlandos(BaseModel):
    """Examen de tejidos blandos"""
    encia_superior: str = Field("normal")
    encia_inferior: str = Field("normal")
    color_encia: str = Field("rosado")
    textura_encia: str = Field("firme")
    sangrado_sondaje: bool = False
    profundidad_sondaje_promedio: Optional[int] = Field(None, ge=0, le=15)
    observaciones: Optional[str] = Field(None, max_length=500)

class ExamenOclusion(BaseModel):
    """Examen de oclusión"""
    clase_angle: Optional[str] = Field(None, description="I|II|III")
    sobremordida_horizontal: Optional[int] = Field(None, ge=-10, le=15)
    sobremordida_vertical: Optional[int] = Field(None, ge=-10, le=15)
    mordida_cruzada: bool = False
    mordida_abierta: bool = False
    linea_media: str = Field("centrada")
    desgaste_oclusal: bool = False
    observaciones: Optional[str] = Field(None, max_length=500)

class ExamenClinicoMejorado(BaseModel):
    """Examen clínico completo"""
    extraoral: ExamenExtraoral = Field(default_factory=ExamenExtraoral)
    intraoral: ExamenIntraoral = Field(default_factory=ExamenIntraoral)
    tejidos_blandos: ExamenTejidosBlandos = Field(default_factory=ExamenTejidosBlandos)
    oclusion: ExamenOclusion = Field(default_factory=ExamenOclusion)
    hallazgos_relevantes: List[str] = Field(default_factory=list)
    impresion_diagnostica_inicial: Optional[str] = Field(None, max_length=1000)
    imagenes_evaluadas: List[str] = Field(default_factory=list)

# ============ SIGNOS VITALES ============

class SignosVitalesMejorados(BaseModel):
    """Signos vitales con validación según rangos argentinos"""
    presion_arterial_sistolica: Optional[int] = Field(None, ge=60, le=250)
    presion_arterial_diastolica: Optional[int] = Field(None, ge=40, le=150)
    frecuencia_cardiaca: Optional[int] = Field(None, ge=30, le=200)
    temperatura: Optional[float] = Field(None, ge=34.0, le=42.0)
    saturacion_oxigeno: Optional[int] = Field(None, ge=70, le=100)
    frecuencia_respiratoria: Optional[int] = Field(None, ge=8, le=40)
    fecha_medicion: datetime = Field(default_factory=datetime.now)
    observaciones: Optional[str] = Field(None, max_length=500)

    @model_validator(mode='after')
    def validar_presion_coherente(self):
        """Valida que sistólica > diastólica"""
        if (self.presion_arterial_sistolica and self.presion_arterial_diastolica):
            if self.presion_arterial_sistolica <= self.presion_arterial_diastolica:
                raise ValueError('Presión sistólica debe ser mayor que diastólica')
        return self

    def get_presion_arterial_formato(self) -> Optional[str]:
        """Retorna PA en formato 120/80"""
        if self.presion_arterial_sistolica and self.presion_arterial_diastolica:
            return f"{self.presion_arterial_sistolica}/{self.presion_arterial_diastolica}"
        return None

    def get_alertas_clinicas(self) -> List[str]:
        """Retorna lista de alertas según valores"""
        alertas = []

        if self.presion_arterial_sistolica and self.presion_arterial_diastolica:
            if self.presion_arterial_sistolica >= 140 or self.presion_arterial_diastolica >= 90:
                alertas.append("HIPERTENSIÓN: Considerar derivación a médico")
            elif self.presion_arterial_sistolica < 90:
                alertas.append("HIPOTENSIÓN: Monitorear durante procedimientos")

        if self.frecuencia_cardiaca:
            if self.frecuencia_cardiaca > 100:
                alertas.append("TAQUICARDIA: Evaluar ansiedad")
            elif self.frecuencia_cardiaca < 60:
                alertas.append("BRADICARDIA: Consultar medicación cardíaca")

        if self.temperatura and self.temperatura > 37.5:
            alertas.append("FEBRÍCULA/FIEBRE: Evaluar infección")

        if self.saturacion_oxigeno and self.saturacion_oxigeno < 95:
            alertas.append("DESATURACIÓN: Oxigenoterapia si <90%")

        return alertas

# ============ SCHEMAS DE EVALUACIÓN ============

class EvaluacionCreateMejorada(BaseModel):
    """Schema para crear evaluación con validación completa"""
    episodio_id: int
    anamnesis: AnamnesisMejorada
    examen_clinico: ExamenClinicoMejorado
    signos_vitales: SignosVitalesMejorados
    notas: Optional[str] = Field(None, max_length=5000)

class EvaluacionResponseMejorada(BaseModel):
    """Response con datos estructurados + alertas"""
    class Config:
        from_attributes = True

    id: int
    episodio_id: int
    anamnesis: AnamnesisMejorada
    examen_clinico: ExamenClinicoMejorado
    signos_vitales: SignosVitalesMejorados
    notas: Optional[str] = None
    creado_en: datetime
    actualizado_en: Optional[datetime] = None

    def get_alertas_clinicas(self) -> List[str]:
        """Calcula alertas basadas en datos"""
        alertas = self.signos_vitales.get_alertas_clinicas()

        # Alertas de anamnesis
        if self.anamnesis.tiene_alergias:
            for alergia in self.anamnesis.alergias:
                if alergia.severidad in ['moderada', 'severa']:
                    alertas.append(f"ALERGIA {alergia.tipo.upper()}: {alergia.sustancia}")

        # Alertas de antecedentes
        for ant in self.anamnesis.antecedentes_medicos:
            if any(e in ant.enfermedad.lower() for e in ['diabetes', 'cardiopatia', 'hemofilia']):
                alertas.append(f"ANTECEDENTE: {ant.enfermedad}")

        return alertas

    def get_riesgo_anestesia(self) -> str:
        """Clasifica riesgo anestésico"""
        if not self.anamnesis.antecedentes_medicos and not self.anamnesis.medicacion_actual:
            return "bajo"

        for ant in self.anamnesis.antecedentes_medicos:
            if any(e in ant.enfermedad.lower() for e in ['cardiopatia', 'insuficiencia']):
                return "alto"

        return "moderado"
