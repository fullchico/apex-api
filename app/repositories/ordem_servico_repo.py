"""
Repository para Ordens de Serviço.
Implementa métodos híbridos: SQLAlchemy ORM para CRUD e SQL nativo para queries complexas.
"""

import logging
from datetime import datetime
from typing import Optional

from psycopg2.extras import RealDictCursor
from sqlalchemy.orm import Session, joinedload

from app.models.ordem_servico import OrdemServico
from app.schemas.ordem_servico import OrdemServicoCreate, OrdemServicoUpdate

logger = logging.getLogger(__name__)


class OrdemServicoRepository:
    """Repository com métodos híbridos para Ordens de Serviço."""

    # =========================================================================
    # Métodos ORM (SQLAlchemy)
    # =========================================================================

    def create(self, db: Session, data: OrdemServicoCreate) -> OrdemServico:
        """
        Cria uma nova Ordem de Serviço.

        Args:
            db: Sessão do SQLAlchemy
            data: Dados para criação

        Returns:
            OrdemServico criada
        """
        ordem_dict = data.model_dump()

        if ordem_dict.get("data_entrada") is None:
            ordem_dict["data_entrada"] = datetime.now()

        ordem = OrdemServico(**ordem_dict)
        db.add(ordem)
        db.commit()
        db.refresh(ordem)
        logger.info(f"Ordem de Serviço criada: {ordem.numero_os}")
        return ordem

    def get_by_id(self, db: Session, id_os: int) -> Optional[OrdemServico]:
        """
        Busca Ordem de Serviço por ID.

        Args:
            db: Sessão do SQLAlchemy
            id_os: ID da ordem

        Returns:
            OrdemServico ou None
        """
        return db.query(OrdemServico).filter(OrdemServico.id_os == id_os).first()

    def get_by_id_with_relationships(
        self, db: Session, id_os: int
    ) -> Optional[OrdemServico]:
        """
        Busca Ordem de Serviço por ID com relacionamentos carregados.

        Args:
            db: Sessão do SQLAlchemy
            id_os: ID da ordem

        Returns:
            OrdemServico com cliente, veiculo, consultor e financeiro ou None
        """
        return (
            db.query(OrdemServico)
            .options(
                joinedload(OrdemServico.cliente),
                joinedload(OrdemServico.veiculo),
                joinedload(OrdemServico.consultor),
                joinedload(OrdemServico.financeiro),
            )
            .filter(OrdemServico.id_os == id_os)
            .first()
        )

    def update(
        self, db: Session, id_os: int, data: OrdemServicoUpdate
    ) -> Optional[OrdemServico]:
        """
        Atualiza uma Ordem de Serviço existente.

        Args:
            db: Sessão do SQLAlchemy
            id_os: ID da ordem
            data: Dados para atualização

        Returns:
            OrdemServico atualizada ou None se não encontrada
        """
        ordem = self.get_by_id(db, id_os)
        if not ordem:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(ordem, field, value)

        db.commit()
        db.refresh(ordem)
        logger.info(f"Ordem de Serviço atualizada: {ordem.numero_os}")
        return ordem

    def delete(self, db: Session, id_os: int) -> bool:
        """
        Deleta uma Ordem de Serviço.

        Args:
            db: Sessão do SQLAlchemy
            id_os: ID da ordem

        Returns:
            True se deletada, False se não encontrada
        """
        ordem = self.get_by_id(db, id_os)
        if not ordem:
            return False

        db.delete(ordem)
        db.commit()
        logger.info(f"Ordem de Serviço deletada: ID {id_os}")
        return True

    def list_simple(
        self, db: Session, skip: int = 0, limit: int = 100
    ) -> list[OrdemServico]:
        """
        Lista Ordens de Serviço com paginação.

        Args:
            db: Sessão do SQLAlchemy
            skip: Quantidade de registros para pular
            limit: Quantidade máxima de registros

        Returns:
            Lista de OrdemServico
        """
        return (
            db.query(OrdemServico)
            .order_by(OrdemServico.data_entrada.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    # =========================================================================
    # Métodos SQL Nativo (psycopg2)
    # =========================================================================

    def find_all_with_details(self, conn, limit: int = 100) -> list[dict]:
        """
        Lista Ordens de Serviço com detalhes via SQL nativo.

        Args:
            conn: Conexão psycopg2
            limit: Quantidade máxima de registros

        Returns:
            Lista de dicionários com dados detalhados
        """
        query = """
            SELECT
                os.id_os,
                os.numero_os,
                os.data_entrada,
                os.data_saida,
                os.data_encerrada,
                os.status,
                c.nome AS cliente_nome,
                c.email AS cliente_email,
                v.placa AS veiculo_placa,
                v.marca AS veiculo_marca,
                v.modelo AS veiculo_modelo,
                f.nome_completo AS consultor_nome,
                fin.valor_total_liquido AS valor_total,
                fin.itens_liquido,
                fin.servicos_liquido
            FROM ordem_servico os
            LEFT JOIN cliente c ON os.id_cliente = c.id_cliente
            LEFT JOIN veiculo v ON os.id_veiculo = v.id_veiculo
            LEFT JOIN funcionario f ON os.id_consultor = f.id_funcionario
            LEFT JOIN financeiro_os fin ON os.id_os = fin.id_os
            ORDER BY os.data_entrada DESC
            LIMIT %s
        """
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute(query, (limit,))
            return cursor.fetchall()
        finally:
            cursor.close()

    def get_by_filters(
        self,
        conn,
        empresa_id: Optional[int] = None,
        cliente_id: Optional[int] = None,
        data_inicio: Optional[datetime] = None,
        data_fim: Optional[datetime] = None,
        status: Optional[str] = None,
        consultor_id: Optional[int] = None,
    ) -> list[dict]:
        """
        Busca Ordens de Serviço com filtros dinâmicos.

        Args:
            conn: Conexão psycopg2
            empresa_id: Filtro por empresa
            cliente_id: Filtro por cliente
            data_inicio: Filtro por data inicial
            data_fim: Filtro por data final
            status: Filtro por status
            consultor_id: Filtro por consultor

        Returns:
            Lista de dicionários com dados filtrados
        """
        query = """
            SELECT
                os.id_os,
                os.numero_os,
                os.data_entrada,
                os.status,
                c.nome AS cliente_nome,
                v.placa AS veiculo_placa,
                f.nome_completo AS consultor_nome,
                fin.valor_total_liquido AS valor_total
            FROM ordem_servico os
            LEFT JOIN cliente c ON os.id_cliente = c.id_cliente
            LEFT JOIN veiculo v ON os.id_veiculo = v.id_veiculo
            LEFT JOIN funcionario f ON os.id_consultor = f.id_funcionario
            LEFT JOIN financeiro_os fin ON os.id_os = fin.id_os
            WHERE 1=1
        """
        params = []

        if empresa_id is not None:
            query += " AND os.id_empresa = %s"
            params.append(empresa_id)

        if cliente_id is not None:
            query += " AND os.id_cliente = %s"
            params.append(cliente_id)

        if data_inicio is not None:
            query += " AND os.data_entrada >= %s"
            params.append(data_inicio)

        if data_fim is not None:
            query += " AND os.data_entrada <= %s"
            params.append(data_fim)

        if status is not None:
            query += " AND os.status = %s"
            params.append(status)

        if consultor_id is not None:
            query += " AND os.id_consultor = %s"
            params.append(consultor_id)

        query += " ORDER BY os.data_entrada DESC LIMIT 500"

        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute(query, tuple(params))
            return cursor.fetchall()
        finally:
            cursor.close()

    def get_relatorio_faturamento(
        self, conn, mes_inicio: datetime, mes_fim: datetime
    ) -> list[dict]:
        """
        Gera relatório de faturamento por consultor.

        Args:
            conn: Conexão psycopg2
            mes_inicio: Data inicial do período
            mes_fim: Data final do período

        Returns:
            Lista de dicionários com faturamento por consultor
        """
        query = """
            SELECT
                f.id_funcionario AS consultor_id,
                f.nome_completo AS consultor_nome,
                COUNT(os.id_os) AS total_os,
                COALESCE(SUM(fin.valor_total_liquido), 0) AS faturamento_total,
                COALESCE(AVG(fin.valor_total_liquido), 0) AS ticket_medio,
                COALESCE(SUM(fin.itens_liquido), 0) AS total_pecas,
                COALESCE(SUM(fin.servicos_liquido), 0) AS total_servicos
            FROM ordem_servico os
            LEFT JOIN funcionario f ON os.id_consultor = f.id_funcionario
            LEFT JOIN financeiro_os fin ON os.id_os = fin.id_os
            WHERE os.data_encerrada BETWEEN %s AND %s
            GROUP BY f.id_funcionario, f.nome_completo
            ORDER BY faturamento_total DESC
        """
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute(query, (mes_inicio, mes_fim))
            return cursor.fetchall()
        finally:
            cursor.close()

    def search_by_cliente_or_placa(self, conn, termo: str) -> list[dict]:
        """
        Busca Ordens de Serviço por nome do cliente ou placa do veículo.

        Args:
            conn: Conexão psycopg2
            termo: Termo de busca

        Returns:
            Lista de dicionários com resultados da busca
        """
        query = """
            SELECT
                os.id_os,
                os.numero_os,
                os.data_entrada,
                os.status,
                c.nome AS cliente_nome,
                v.placa AS veiculo_placa,
                v.modelo AS veiculo_modelo,
                fin.valor_total_liquido AS valor_total
            FROM ordem_servico os
            LEFT JOIN cliente c ON os.id_cliente = c.id_cliente
            LEFT JOIN veiculo v ON os.id_veiculo = v.id_veiculo
            LEFT JOIN financeiro_os fin ON os.id_os = fin.id_os
            WHERE c.nome ILIKE %s OR v.placa ILIKE %s
            ORDER BY os.data_entrada DESC
            LIMIT 100
        """
        termo_like = f"%{termo}%"
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute(query, (termo_like, termo_like))
            return cursor.fetchall()
        finally:
            cursor.close()

    def get_estatisticas(self, conn, empresa_id: Optional[int] = None) -> dict:
        """
        Retorna estatísticas gerais de Ordens de Serviço.

        Args:
            conn: Conexão psycopg2
            empresa_id: Filtro opcional por empresa

        Returns:
            Dicionário com estatísticas
        """
        query = """
            SELECT
                COUNT(os.id_os) AS total_os,
                COUNT(CASE WHEN os.data_encerrada IS NOT NULL THEN 1 END) AS os_encerradas,
                COUNT(CASE WHEN os.data_encerrada IS NULL THEN 1 END) AS os_abertas,
                COALESCE(SUM(fin.valor_total_liquido), 0) AS faturamento_total,
                COALESCE(AVG(fin.valor_total_liquido), 0) AS ticket_medio
            FROM ordem_servico os
            LEFT JOIN financeiro_os fin ON os.id_os = fin.id_os
        """
        params = []

        if empresa_id is not None:
            query += " WHERE os.id_empresa = %s"
            params.append(empresa_id)

        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute(query, tuple(params) if params else None)
            result = cursor.fetchone()
            return dict(result) if result else {}
        finally:
            cursor.close()
