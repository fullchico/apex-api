"""
Schemas para upload de CSV.
"""

from pydantic import BaseModel, ConfigDict


class EstatisticasImportacao(BaseModel):
    """Estatísticas detalhadas da importação."""

    empresas_criadas: int = 0
    clientes_criados: int = 0
    veiculos_criados: int = 0
    funcionarios_criados: int = 0
    ordens_criadas: int = 0
    financeiros_criados: int = 0

    model_config = ConfigDict(from_attributes=True)


class CSVUploadResponse(BaseModel):
    """Response do upload otimizado."""

    message: str
    total_linhas: int
    importadas: int
    tempo_processamento: float
    velocidade_linhas_por_segundo: float
    estatisticas: EstatisticasImportacao

    model_config = ConfigDict(from_attributes=True)


class CSVUploadError(BaseModel):
    """Resposta de erro no upload."""

    message: str
    erro: str
    linha: int | None = None
    coluna: str | None = None

    model_config = ConfigDict(from_attributes=True)
