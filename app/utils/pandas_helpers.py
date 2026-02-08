"""
Funções utilitárias para transformações Pandas.
Operações vetorizadas para máxima performance.
"""

import re
import unicodedata

import pandas as pd


def limpar_texto_series(series: pd.Series) -> pd.Series:
    """
    Limpar série de texto.

    - Strip de espaços
    - Substituir None por ''

    Args:
        series: Série Pandas com texto

    Returns:
        Série limpa
    """
    return series.astype(str).str.strip().replace("nan", "").fillna("")


def normalizar_nome(series: pd.Series) -> pd.Series:
    """
    Normalizar nomes próprios.

    - Strip
    - Title case

    Args:
        series: Série com nomes

    Returns:
        Série normalizada
    """
    return series.astype(str).str.strip().str.title().replace("Nan", "").fillna("")


def normalizar_placa(series: pd.Series) -> pd.Series:
    """
    Normalizar placas de veículos.

    - Upper case
    - Remove espaços e caracteres especiais

    Args:
        series: Série com placas

    Returns:
        Série normalizada
    """
    return (
        series.astype(str)
        .str.upper()
        .str.replace(r"[^A-Z0-9]", "", regex=True)
        .replace("NAN", "")
        .fillna("")
    )


def normalizar_email(series: pd.Series) -> pd.Series:
    """
    Normalizar emails.

    - Lower case
    - Strip

    Args:
        series: Série com emails

    Returns:
        Série normalizada
    """
    return series.astype(str).str.lower().str.strip().replace("nan", "").fillna("")


def converter_moeda_brasileira(series: pd.Series) -> pd.Series:
    """
    Converter valores monetários brasileiros para float.

    Exemplos:
        'R$ 1.234,56' → 1234.56
        '1.234,56' → 1234.56
        '1234.56' → 1234.56
        '' → 0.0
        None → 0.0

    Args:
        series: Série com valores monetários

    Returns:
        Série com floats
    """
    return (
        series.astype(str)
        .str.replace("R$", "", regex=False)
        .str.replace(" ", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
        .str.strip()
        .replace("", "0")
        .replace("nan", "0")
        .astype(float)
        .fillna(0.0)
    )


def converter_data_brasileira(series: pd.Series, formato: str = "%d/%m/%Y") -> pd.Series:
    """
    Converter datas do formato brasileiro.

    Formatos suportados:
        - '25/12/2023'
        - '25/12/2023 14:30'
        - '25/12/2023 14:30:00'

    Args:
        series: Série com datas em texto
        formato: Formato da data (padrão: %d/%m/%Y)

    Returns:
        Série com datetime
    """
    return pd.to_datetime(series, format=formato, errors="coerce")


def converter_inteiro(series: pd.Series) -> pd.Series:
    """
    Converter série para inteiro.

    - Remove pontos de milhar
    - Converte para int
    - fillna(0)

    Args:
        series: Série numérica

    Returns:
        Série com inteiros
    """
    return (
        series.astype(str)
        .str.replace(".", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
        .replace("", "0")
        .replace("nan", "0")
        .astype(float)
        .fillna(0)
        .astype(int)
    )


def criar_codigo_funcionario(nome: str) -> str:
    """
    Criar código de funcionário a partir do nome.

    Remove acentos e caracteres especiais.

    Exemplo:
        'João da Silva' → 'JOAO_DA_SILVA'

    Args:
        nome: Nome do funcionário

    Returns:
        Código normalizado
    """
    if not nome or pd.isna(nome):
        return ""

    # Remove acentos
    texto = unicodedata.normalize("NFKD", str(nome))
    texto = texto.encode("ASCII", "ignore").decode("ASCII")

    # Upper e substitui espaços
    texto = texto.upper().strip()
    texto = re.sub(r"\s+", "_", texto)
    texto = re.sub(r"[^A-Z0-9_]", "", texto)

    return texto


def extrair_unicos_nao_vazios(df: pd.DataFrame, colunas: list[str]) -> pd.DataFrame:
    """
    Extrair valores únicos não vazios de colunas.

    Args:
        df: DataFrame fonte
        colunas: Lista de colunas

    Returns:
        DataFrame com valores únicos (baseado na primeira coluna)
    """
    # A primeira coluna é a chave primária (ex: Cliente, Placa, etc)
    primeira_coluna = colunas[0]
    
    # Remover linhas onde a primeira coluna é vazia ANTES do drop_duplicates
    df_limpo = df[colunas].copy()
    df_limpo = df_limpo[
        df_limpo[primeira_coluna].notna()
        & (df_limpo[primeira_coluna].astype(str).str.strip() != "")
        & (df_limpo[primeira_coluna].astype(str) != "nan")
    ]
    
    # Manter apenas a primeira ocorrência de cada valor único na coluna primária
    # Isso evita o erro "ON CONFLICT DO UPDATE command cannot affect row a second time"
    resultado = df_limpo.drop_duplicates(subset=[primeira_coluna], keep="first")

    return resultado
