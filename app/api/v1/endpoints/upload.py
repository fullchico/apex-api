"""
Endpoints para upload de arquivos CSV.
"""

import logging
import os
import tempfile
from datetime import datetime

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.core.database import get_raw_connection_dependency
from app.schemas.csv_upload import CSVUploadResponse, EstatisticasImportacao
from app.services.csv_importer_optimized import CSVImporterOptimized

logger = logging.getLogger(__name__)

router = APIRouter()

# Configurações
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB


@router.post(
    "/upload-csv",
    response_model=CSVUploadResponse,
    tags=["Upload"],
    summary="Upload de CSV otimizado",
    description="""
    Upload de arquivo CSV com importação otimizada.

    **Performance esperada:**
    - 1500 linhas em ~5-8 segundos
    - 10x mais rápido que abordagem tradicional

    **Requisitos do arquivo:**
    - Formato: CSV
    - Encoding: UTF-8
    - Tamanho máximo: 50MB
    - Linhas 1-2: Headers (serão ignorados)
    - Linha 3: Nomes das colunas
    - Linha 4+: Dados

    **Processo:**
    1. Validação do arquivo
    2. Transformação com Pandas (limpeza, conversão de datas/valores)
    3. Inserção em massa com psycopg2 execute_values
    4. Commit único ao final (transação atômica)
    """,
)
async def upload_csv_otimizado(
    file: UploadFile = File(..., description="Arquivo CSV para importação"),
    conn=Depends(get_raw_connection_dependency),
):
    """
    Upload otimizado de CSV usando Pandas + execute_values.

    Retorna estatísticas detalhadas da importação.
    """
    # =========================================================================
    # Validações
    # =========================================================================

    # Verificar extensão
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Apenas arquivos .csv são permitidos",
        )

    # Verificar content type
    if file.content_type and file.content_type not in [
        "text/csv",
        "application/csv",
        "text/plain",
        "application/vnd.ms-excel",
    ]:
        logger.warning(f"Content-Type incomum: {file.content_type}")

    # Ler conteúdo
    content = await file.read()

    # Verificar tamanho
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"Arquivo muito grande. Máximo: {MAX_FILE_SIZE // (1024*1024)}MB",
        )

    # Verificar se não está vazio
    if len(content) == 0:
        raise HTTPException(
            status_code=400,
            detail="Arquivo vazio",
        )

    # =========================================================================
    # Salvar arquivo temporário
    # =========================================================================

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    temp_dir = tempfile.gettempdir()
    temp_path = os.path.join(temp_dir, f"{timestamp}_{file.filename}")

    try:
        # Salvar arquivo
        logger.info(f"Salvando arquivo temporário: {temp_path}")
        with open(temp_path, "wb") as f:
            f.write(content)

        # =====================================================================
        # Processar CSV
        # =====================================================================

        logger.info(f"Processando arquivo: {file.filename}")

        importer = CSVImporterOptimized()
        resultado = importer.processar_csv_otimizado(temp_path, conn)

        # Calcular velocidade
        if resultado["tempo_processamento"] > 0:
            velocidade = resultado["importadas"] / resultado["tempo_processamento"]
        else:
            velocidade = 0

        # Construir resposta
        return CSVUploadResponse(
            message="Importação concluída com sucesso",
            total_linhas=resultado["total_linhas"],
            importadas=resultado["importadas"],
            tempo_processamento=resultado["tempo_processamento"],
            velocidade_linhas_por_segundo=round(velocidade, 2),
            estatisticas=EstatisticasImportacao(**resultado["estatisticas"]),
        )

    except Exception as e:
        logger.error(f"Erro no upload: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao processar arquivo: {str(e)}",
        )

    finally:
        # Limpar arquivo temporário
        if os.path.exists(temp_path):
            os.remove(temp_path)
            logger.info(f"Arquivo temporário removido: {temp_path}")


@router.get(
    "/upload-csv/exemplo",
    tags=["Upload"],
    summary="Exemplo de estrutura do CSV",
)
async def exemplo_csv():
    """
    Retorna exemplo da estrutura esperada do CSV.
    """
    return {
        "descricao": "Estrutura esperada do arquivo CSV",
        "encoding": "UTF-8",
        "separador": "vírgula",
        "estrutura": {
            "linha_1": "Header vazio (será ignorado)",
            "linha_2": "Header vazio (será ignorado)",
            "linha_3": "Nomes das colunas",
            "linha_4_em_diante": "Dados",
        },
        "colunas_esperadas": [
            "Empresa",
            "N° da OS",
            "Cliente",
            "E-mail do Cliente",
            "Endereço",
            "UF",
            "Placa",
            "Chassi",
            "Marca",
            "Modelo",
            "Ano de Fabricação",
            "Consultor",
            "Produtivo",
            "Data de Entrada",
            "Data de Saída",
            "Data Encerrada",
            "TMO Ref",
            "TMO - Descrição",
            "Status",
            "KM Inicial",
            "Observação",
            "Itens Líquido",
            "Serviços Líquido",
            "Valor Total Líquido",
            "Desconto Total",
        ],
        "formatos": {
            "datas": "DD/MM/YYYY (ex: 25/12/2023)",
            "valores_monetarios": "R$ 1.234,56 ou 1234.56",
            "placa": "ABC1234 ou ABC-1234",
        },
    }
