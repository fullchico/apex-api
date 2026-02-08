"""
SQLAlchemy Models para o sistema de Ordens de Serviço.
Todas as tabelas pertencem ao schema 'os_schema'.
"""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

SCHEMA = "os_schema"


# =============================================================================
# Empresa
# =============================================================================


class Empresa(Base):
    """Model para a tabela empresa."""

    __tablename__ = "empresa"
    __table_args__ = {"schema": SCHEMA}

    id_empresa: Mapped[int] = mapped_column(Integer, primary_key=True)
    codigo_empresa: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    nome_completo: Mapped[str] = mapped_column(String(255), nullable=False)
    nome_curto: Mapped[str | None] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    ordens_servico: Mapped[list["OrdemServico"]] = relationship(
        back_populates="empresa"
    )


# =============================================================================
# Funcionario
# =============================================================================


class Funcionario(Base):
    """Model para a tabela funcionario."""

    __tablename__ = "funcionario"
    __table_args__ = {"schema": SCHEMA}

    id_funcionario: Mapped[int] = mapped_column(Integer, primary_key=True)
    codigo_funcionario: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False
    )
    nome_completo: Mapped[str] = mapped_column(String(255), nullable=False)
    tipo: Mapped[str | None] = mapped_column(String(50))
    ativo: Mapped[bool | None] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    ordens_servico: Mapped[list["OrdemServico"]] = relationship(
        back_populates="consultor"
    )


# =============================================================================
# Cliente
# =============================================================================


class Cliente(Base):
    """Model para a tabela cliente."""

    __tablename__ = "cliente"
    __table_args__ = {"schema": SCHEMA}

    id_cliente: Mapped[int] = mapped_column(Integer, primary_key=True)
    nome: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255))
    endereco: Mapped[str | None] = mapped_column(Text)
    uf: Mapped[str | None] = mapped_column(String(2))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    veiculos: Mapped[list["Veiculo"]] = relationship(back_populates="cliente")
    ordens_servico: Mapped[list["OrdemServico"]] = relationship(
        back_populates="cliente"
    )


# =============================================================================
# Veiculo
# =============================================================================


class Veiculo(Base):
    """Model para a tabela veiculo."""

    __tablename__ = "veiculo"
    __table_args__ = {"schema": SCHEMA}

    id_veiculo: Mapped[int] = mapped_column(Integer, primary_key=True)
    id_cliente: Mapped[int | None] = mapped_column(
        Integer, ForeignKey(f"{SCHEMA}.cliente.id_cliente")
    )
    placa: Mapped[str | None] = mapped_column(String(20))
    chassi: Mapped[str | None] = mapped_column(String(50))
    marca: Mapped[str | None] = mapped_column(String(100))
    modelo: Mapped[str | None] = mapped_column(String(255))
    ano_fabricacao: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    cliente: Mapped["Cliente"] = relationship(back_populates="veiculos")
    ordens_servico: Mapped[list["OrdemServico"]] = relationship(
        back_populates="veiculo"
    )


# =============================================================================
# Ordem de Serviço
# =============================================================================


class OrdemServico(Base):
    """Model para a tabela ordem_servico."""

    __tablename__ = "ordem_servico"
    __table_args__ = {"schema": SCHEMA}

    id_os: Mapped[int] = mapped_column(Integer, primary_key=True)
    numero_os: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    id_empresa: Mapped[int | None] = mapped_column(
        Integer, ForeignKey(f"{SCHEMA}.empresa.id_empresa")
    )
    id_cliente: Mapped[int | None] = mapped_column(
        Integer, ForeignKey(f"{SCHEMA}.cliente.id_cliente")
    )
    id_veiculo: Mapped[int | None] = mapped_column(
        Integer, ForeignKey(f"{SCHEMA}.veiculo.id_veiculo")
    )
    id_consultor: Mapped[int | None] = mapped_column(
        Integer, ForeignKey(f"{SCHEMA}.funcionario.id_funcionario")
    )
    tmo_ref: Mapped[str | None] = mapped_column(String(50))
    tmo_descricao: Mapped[str | None] = mapped_column(String(255))
    data_entrada: Mapped[datetime | None] = mapped_column(DateTime)
    data_saida: Mapped[datetime | None] = mapped_column(DateTime)
    data_encerrada: Mapped[datetime | None] = mapped_column(DateTime)
    km_inicial: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[str | None] = mapped_column(String(50))
    observacao: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    empresa: Mapped["Empresa"] = relationship(back_populates="ordens_servico")
    cliente: Mapped["Cliente"] = relationship(back_populates="ordens_servico")
    veiculo: Mapped["Veiculo"] = relationship(back_populates="ordens_servico")
    consultor: Mapped["Funcionario"] = relationship(back_populates="ordens_servico")
    itens: Mapped[list["ItemOS"]] = relationship(
        back_populates="ordem_servico", cascade="all, delete-orphan"
    )
    servicos: Mapped[list["ServicoOS"]] = relationship(
        back_populates="ordem_servico", cascade="all, delete-orphan"
    )
    financeiro: Mapped["FinanceiroOS"] = relationship(
        back_populates="ordem_servico", uselist=False, cascade="all, delete-orphan"
    )
    garantia: Mapped["GarantiaOS"] = relationship(
        back_populates="ordem_servico", uselist=False, cascade="all, delete-orphan"
    )


# =============================================================================
# Item OS
# =============================================================================


class ItemOS(Base):
    """Model para a tabela item_os (peças/produtos)."""

    __tablename__ = "item_os"
    __table_args__ = {"schema": SCHEMA}

    id_item: Mapped[int] = mapped_column(Integer, primary_key=True)
    id_os: Mapped[int] = mapped_column(
        Integer, ForeignKey(f"{SCHEMA}.ordem_servico.id_os", ondelete="CASCADE")
    )
    descricao: Mapped[str | None] = mapped_column(String(255))
    valor_bruto: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    desconto_valor: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    valor_liquido: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # Relationships
    ordem_servico: Mapped["OrdemServico"] = relationship(back_populates="itens")


# =============================================================================
# Serviço OS
# =============================================================================


class ServicoOS(Base):
    """Model para a tabela servico_os (mão de obra)."""

    __tablename__ = "servico_os"
    __table_args__ = {"schema": SCHEMA}

    id_servico: Mapped[int] = mapped_column(Integer, primary_key=True)
    id_os: Mapped[int] = mapped_column(
        Integer, ForeignKey(f"{SCHEMA}.ordem_servico.id_os", ondelete="CASCADE")
    )
    descricao: Mapped[str | None] = mapped_column(String(255))
    valor_bruto: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    desconto_valor: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    valor_liquido: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # Relationships
    ordem_servico: Mapped["OrdemServico"] = relationship(back_populates="servicos")


# =============================================================================
# Financeiro OS
# =============================================================================


class FinanceiroOS(Base):
    """Model para a tabela financeiro_os (totalizadores)."""

    __tablename__ = "financeiro_os"
    __table_args__ = {"schema": SCHEMA}

    id_financeiro: Mapped[int] = mapped_column(Integer, primary_key=True)
    id_os: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(f"{SCHEMA}.ordem_servico.id_os", ondelete="CASCADE"),
        unique=True,
    )
    itens_liquido: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    servicos_liquido: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    valor_total_liquido: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    desconto_total: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # Relationships
    ordem_servico: Mapped["OrdemServico"] = relationship(back_populates="financeiro")


# =============================================================================
# Garantia OS
# =============================================================================


class GarantiaOS(Base):
    """Model para a tabela garantia_os."""

    __tablename__ = "garantia_os"
    __table_args__ = {"schema": SCHEMA}

    id_garantia: Mapped[int] = mapped_column(Integer, primary_key=True)
    id_os: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(f"{SCHEMA}.ordem_servico.id_os", ondelete="CASCADE"),
        unique=True,
    )
    numero_contrato: Mapped[str | None] = mapped_column(String(50))
    tipo_garantia: Mapped[str | None] = mapped_column(String(100))
    data_autorizacao: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # Relationships
    ordem_servico: Mapped["OrdemServico"] = relationship(back_populates="garantia")
