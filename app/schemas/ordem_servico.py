"""
Pydantic Schemas para validação e serialização de Ordens de Serviço.
"""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# =============================================================================
# Schemas Base
# =============================================================================


class OrdemServicoBase(BaseModel):
    """Schema base com campos comuns de Ordem de Serviço."""

    numero_os: str = Field(..., min_length=1, max_length=50)
    id_empresa: int | None = None
    id_cliente: int | None = None
    id_veiculo: int | None = None
    id_consultor: int | None = None
    tmo_ref: str | None = Field(None, max_length=50)
    tmo_descricao: str | None = Field(None, max_length=255)
    data_entrada: datetime | None = None
    data_saida: datetime | None = None
    data_encerrada: datetime | None = None
    km_inicial: int | None = Field(None, ge=0)
    status: str | None = Field(None, max_length=50)
    observacao: str | None = None


# =============================================================================
# Schemas Request
# =============================================================================


class OrdemServicoCreate(OrdemServicoBase):
    """Schema para criação de Ordem de Serviço."""

    pass


class OrdemServicoUpdate(BaseModel):
    """Schema para atualização de Ordem de Serviço. Todos campos opcionais."""

    numero_os: str | None = Field(None, min_length=1, max_length=50)
    id_empresa: int | None = None
    id_cliente: int | None = None
    id_veiculo: int | None = None
    id_consultor: int | None = None
    tmo_ref: str | None = Field(None, max_length=50)
    tmo_descricao: str | None = Field(None, max_length=255)
    data_entrada: datetime | None = None
    data_saida: datetime | None = None
    data_encerrada: datetime | None = None
    km_inicial: int | None = Field(None, ge=0)
    status: str | None = Field(None, max_length=50)
    observacao: str | None = None


# =============================================================================
# Schemas Response - Simples
# =============================================================================


class ClienteSimples(BaseModel):
    """Schema simplificado de Cliente."""

    id_cliente: int
    nome: str
    email: str | None = None

    model_config = ConfigDict(from_attributes=True)


class VeiculoSimples(BaseModel):
    """Schema simplificado de Veículo."""

    id_veiculo: int
    placa: str | None = None
    marca: str | None = None
    modelo: str | None = None

    model_config = ConfigDict(from_attributes=True)


class ConsultorSimples(BaseModel):
    """Schema simplificado de Consultor/Funcionário."""

    id_funcionario: int
    nome_completo: str
    tipo: str | None = None

    model_config = ConfigDict(from_attributes=True)


class FinanceiroSimples(BaseModel):
    """Schema simplificado de Financeiro."""

    id_financeiro: int
    itens_liquido: Decimal | None = None
    servicos_liquido: Decimal | None = None
    valor_total_liquido: Decimal | None = None
    desconto_total: Decimal | None = None

    model_config = ConfigDict(from_attributes=True)


# =============================================================================
# Schemas Response - Ordem de Serviço
# =============================================================================


class OrdemServicoResponse(OrdemServicoBase):
    """Schema de resposta básica de Ordem de Serviço."""

    id_os: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class OrdemServicoComRelacionamentos(OrdemServicoResponse):
    """Schema de resposta com objetos nested via ORM."""

    cliente: ClienteSimples | None = None
    veiculo: VeiculoSimples | None = None
    consultor: ConsultorSimples | None = None
    financeiro: FinanceiroSimples | None = None

    model_config = ConfigDict(from_attributes=True)


class OrdemServicoDetalhado(BaseModel):
    """Schema de resposta detalhada via SQL nativo."""

    id_os: int
    numero_os: str
    data_entrada: datetime | None = None
    data_saida: datetime | None = None
    data_encerrada: datetime | None = None
    status: str | None = None
    cliente_nome: str | None = None
    cliente_email: str | None = None
    veiculo_placa: str | None = None
    veiculo_marca: str | None = None
    veiculo_modelo: str | None = None
    consultor_nome: str | None = None
    valor_total: Decimal | None = None
    itens_liquido: Decimal | None = None
    servicos_liquido: Decimal | None = None

    model_config = ConfigDict(from_attributes=True)


# =============================================================================
# Schemas Filtros
# =============================================================================


class OrdemServicoFiltros(BaseModel):
    """Schema para filtros de busca avançada."""

    id_empresa: int | None = None
    id_cliente: int | None = None
    id_consultor: int | None = None
    status: str | None = None
    data_inicio: datetime | None = None
    data_fim: datetime | None = None


# =============================================================================
# Schemas Relatórios
# =============================================================================


class RelatorioFaturamento(BaseModel):
    """Schema para relatório de faturamento por consultor."""

    consultor_id: int | None = None
    consultor_nome: str | None = None
    total_os: int
    faturamento_total: Decimal | None = None
    ticket_medio: Decimal | None = None
    total_pecas: Decimal | None = None
    total_servicos: Decimal | None = None

    model_config = ConfigDict(from_attributes=True)


class RelatorioMensal(BaseModel):
    """Schema para relatório mensal."""

    mes: int
    ano: int
    total_os: int
    faturamento_total: Decimal | None = None
    ticket_medio: Decimal | None = None

    model_config = ConfigDict(from_attributes=True)


class Estatisticas(BaseModel):
    """Schema para estatísticas gerais."""

    total_os: int
    os_encerradas: int
    os_abertas: int
    faturamento_total: Decimal | None = None
    ticket_medio: Decimal | None = None

    model_config = ConfigDict(from_attributes=True)
