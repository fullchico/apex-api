"""
Aplicação FastAPI para gestão de Ordens de Serviço Automotivo.
"""

import logging
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import (
    close_connection_pool,
    get_db,
    get_raw_connection_dependency,
    init_connection_pool,
    test_connection,
)
from app.api.v1.endpoints import upload
from app.repositories.ordem_servico_repo import OrdemServicoRepository
from app.schemas.ordem_servico import (
    Estatisticas,
    OrdemServicoComRelacionamentos,
    OrdemServicoCreate,
    OrdemServicoDetalhado,
    OrdemServicoResponse,
    OrdemServicoUpdate,
    RelatorioFaturamento,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# =============================================================================
# Lifespan Events
# =============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia startup e shutdown da aplicação."""
    # Startup
    logger.info("Iniciando aplicação...")
    init_connection_pool()
    connection_status = test_connection()
    logger.info(f"Status das conexões: {connection_status}")

    yield

    # Shutdown
    logger.info("Encerrando aplicação...")
    close_connection_pool()


# =============================================================================
# Configuração da Aplicação
# =============================================================================

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="API REST para gestão de Ordens de Serviço Automotivo",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(upload.router, prefix=settings.API_V1_STR)

repo = OrdemServicoRepository()


# =============================================================================
# Endpoints Básicos
# =============================================================================


@app.get("/", tags=["Root"])
def root():
    """Retorna informações da API."""
    return {
        "app": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health", tags=["Root"])
def health_check():
    """Verifica saúde da aplicação e conexões."""
    status = test_connection()
    if not status["orm"] or not status["raw"]:
        raise HTTPException(status_code=503, detail=status)
    return {"status": "healthy", "connections": status}


@app.get("/debug/count", tags=["Debug"])
def debug_count(conn=Depends(get_raw_connection_dependency)):
    """Conta registros em todas as tabelas."""
    cursor = conn.cursor()
    try:
        counts = {}
        tabelas = ["empresa", "cliente", "veiculo", "funcionario", "ordem_servico", "financeiro_os", "item_os", "servico_os", "garantia_os"]
        
        for tabela in tabelas:
            cursor.execute(f"SELECT COUNT(*) FROM os_schema.{tabela}")
            counts[tabela] = cursor.fetchone()[0]
        
        return counts
    finally:
        cursor.close()


@app.get("/debug/amostra", tags=["Debug"])
def debug_amostra(conn=Depends(get_raw_connection_dependency)):
    """Mostra amostra de registros de cada tabela."""
    cursor = conn.cursor()
    try:
        resultado = {}
        
        # Empresas
        cursor.execute("SELECT codigo_empresa, nome_completo FROM os_schema.empresa LIMIT 3")
        resultado["empresas"] = cursor.fetchall()
        
        # Clientes
        cursor.execute("SELECT nome, email FROM os_schema.cliente LIMIT 3")
        resultado["clientes"] = cursor.fetchall()
        
        # Funcionários
        cursor.execute("SELECT codigo_funcionario, nome_completo FROM os_schema.funcionario LIMIT 3")
        resultado["funcionarios"] = cursor.fetchall()
        
        # Ordens
        cursor.execute("SELECT numero_os, data_entrada FROM os_schema.ordem_servico LIMIT 3")
        resultado["ordens"] = cursor.fetchall()
        
        # Financeiro
        cursor.execute("SELECT id_os, valor_total_liquido FROM os_schema.financeiro_os LIMIT 3")
        resultado["financeiro"] = cursor.fetchall()
        
        return resultado
    finally:
        cursor.close()


# =============================================================================
# Endpoints ORM
# =============================================================================


@app.post(
    f"{settings.API_V1_STR}/ordens-servico",
    response_model=OrdemServicoResponse,
    status_code=201,
    tags=["Ordens de Serviço - ORM"],
)
def criar_ordem_servico(data: OrdemServicoCreate, db: Session = Depends(get_db)):
    """Cria uma nova Ordem de Serviço."""
    try:
        ordem = repo.create(db, data)
        return ordem
    except Exception as e:
        logger.error(f"Erro ao criar ordem: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get(
    f"{settings.API_V1_STR}/ordens-servico/{{id_os}}",
    response_model=OrdemServicoResponse,
    tags=["Ordens de Serviço - ORM"],
)
def buscar_ordem_por_id(id_os: int, db: Session = Depends(get_db)):
    """Busca uma Ordem de Serviço por ID."""
    ordem = repo.get_by_id(db, id_os)
    if not ordem:
        raise HTTPException(status_code=404, detail="Ordem de Serviço não encontrada")
    return ordem


@app.get(
    f"{settings.API_V1_STR}/ordens-servico/{{id_os}}/completa",
    response_model=OrdemServicoComRelacionamentos,
    tags=["Ordens de Serviço - ORM"],
)
def buscar_ordem_completa(id_os: int, db: Session = Depends(get_db)):
    """Busca uma Ordem de Serviço com todos os relacionamentos."""
    ordem = repo.get_by_id_with_relationships(db, id_os)
    if not ordem:
        raise HTTPException(status_code=404, detail="Ordem de Serviço não encontrada")
    return ordem


@app.put(
    f"{settings.API_V1_STR}/ordens-servico/{{id_os}}",
    response_model=OrdemServicoResponse,
    tags=["Ordens de Serviço - ORM"],
)
def atualizar_ordem(
    id_os: int, data: OrdemServicoUpdate, db: Session = Depends(get_db)
):
    """Atualiza uma Ordem de Serviço existente."""
    ordem = repo.update(db, id_os, data)
    if not ordem:
        raise HTTPException(status_code=404, detail="Ordem de Serviço não encontrada")
    return ordem


@app.delete(
    f"{settings.API_V1_STR}/ordens-servico/{{id_os}}",
    status_code=204,
    tags=["Ordens de Serviço - ORM"],
)
def deletar_ordem(id_os: int, db: Session = Depends(get_db)):
    """Deleta uma Ordem de Serviço."""
    if not repo.delete(db, id_os):
        raise HTTPException(status_code=404, detail="Ordem de Serviço não encontrada")
    return None


@app.get(
    f"{settings.API_V1_STR}/ordens-servico/simples/lista",
    response_model=list[OrdemServicoResponse],
    tags=["Ordens de Serviço - ORM"],
)
def listar_ordens_simples(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Lista Ordens de Serviço com paginação."""
    return repo.list_simple(db, skip=skip, limit=limit)


# =============================================================================
# Endpoints SQL Nativo
# =============================================================================


@app.get(
    f"{settings.API_V1_STR}/ordens-servico",
    response_model=list[OrdemServicoDetalhado],
    tags=["Ordens de Serviço - SQL Nativo"],
)
def listar_ordens_detalhadas(
    limit: int = Query(100, ge=1, le=500),
    conn=Depends(get_raw_connection_dependency),
):
    """Lista Ordens de Serviço com detalhes via SQL nativo."""
    return repo.find_all_with_details(conn, limit=limit)


@app.get(
    f"{settings.API_V1_STR}/ordens-servico/busca-avancada",
    response_model=list[OrdemServicoDetalhado],
    tags=["Ordens de Serviço - SQL Nativo"],
)
def busca_avancada(
    empresa_id: Optional[int] = Query(None),
    cliente_id: Optional[int] = Query(None),
    consultor_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None, max_length=50),
    data_inicio: Optional[datetime] = Query(None),
    data_fim: Optional[datetime] = Query(None),
    conn=Depends(get_raw_connection_dependency),
):
    """Busca Ordens de Serviço com filtros dinâmicos."""
    return repo.get_by_filters(
        conn,
        empresa_id=empresa_id,
        cliente_id=cliente_id,
        data_inicio=data_inicio,
        data_fim=data_fim,
        status=status,
        consultor_id=consultor_id,
    )


@app.get(
    f"{settings.API_V1_STR}/ordens-servico/buscar",
    response_model=list[OrdemServicoDetalhado],
    tags=["Ordens de Serviço - SQL Nativo"],
)
def buscar_por_texto(
    termo: str = Query(..., min_length=2, max_length=100),
    conn=Depends(get_raw_connection_dependency),
):
    """Busca Ordens de Serviço por nome do cliente ou placa."""
    return repo.search_by_cliente_or_placa(conn, termo)


# =============================================================================
# Endpoints Relatórios
# =============================================================================


@app.get(
    f"{settings.API_V1_STR}/relatorios/faturamento-consultor",
    response_model=list[RelatorioFaturamento],
    tags=["Relatórios"],
)
def relatorio_faturamento_consultor(
    mes_inicio: datetime = Query(...),
    mes_fim: datetime = Query(...),
    conn=Depends(get_raw_connection_dependency),
):
    """Gera relatório de faturamento por consultor."""
    return repo.get_relatorio_faturamento(conn, mes_inicio, mes_fim)


@app.get(
    f"{settings.API_V1_STR}/estatisticas",
    response_model=Estatisticas,
    tags=["Relatórios"],
)
def estatisticas_gerais(
    empresa_id: Optional[int] = Query(None),
    conn=Depends(get_raw_connection_dependency),
):
    """Retorna estatísticas gerais de Ordens de Serviço."""
    return repo.get_estatisticas(conn, empresa_id)


# =============================================================================
# Main
# =============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
