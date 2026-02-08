"""
Importador de CSV otimizado usando Pandas + psycopg2 execute_values.
Performance: ~1500 linhas em menos de 10 segundos.
"""

import logging
import time
from typing import Any

import pandas as pd
import psycopg2.extras

from app.utils.pandas_helpers import (
    converter_data_brasileira,
    converter_inteiro,
    converter_moeda_brasileira,
    criar_codigo_funcionario,
    extrair_unicos_nao_vazios,
    normalizar_email,
    normalizar_nome,
    normalizar_placa,
)

logger = logging.getLogger(__name__)


class CSVImporterOptimized:
    """
    Importador de CSV otimizado para máxima performance.

    Usa Pandas para transformação e psycopg2 execute_values para inserção em massa.
    """

    # Mapeamento de colunas do CSV para nomes internos
    # Suporta múltiplas variações de nomes de colunas
    COLUNAS_MAP = {
        "Empresa": "empresa",
        "N° da OS": "numero_os",
        "ID O.S.": "numero_os",  # Variação alternativa
        "Cliente": "cliente",
        "E-mail do Cliente": "email_cliente",
        "E-mail": "email_cliente",  # Variação alternativa
        "Endereço": "endereco",
        "UF": "uf",
        "UF. Cliente": "uf",  # Variação alternativa
        "Placa": "placa",
        "Chassi": "chassi",
        "Marca": "marca",
        "Marca do Veiculo": "marca",  # Variação alternativa
        "Modelo": "modelo",
        # Nota: CSV não tem "Ano de Fabricação", campo ficará NULL
        "Consultor": "consultor",
        "Produtivo": "produtivo",
        "Data de Entrada": "data_entrada",
        "Entrada": "data_entrada",  # Variação alternativa
        "Data de Saída": "data_saida",
        "Saída": "data_saida",  # Variação alternativa
        "Data Encerrada": "data_encerrada",
        "Encerrada": "data_encerrada",  # Variação alternativa
        "TMO Ref": "tmo_ref",
        "TMO Ref.": "tmo_ref",  # Variação alternativa
        "TMO - Descrição": "tmo_descricao",
        "TMO Descrição": "tmo_descricao",  # Variação alternativa
        "Status": "status",
        "Status DEPS": "status",  # Variação alternativa
        "KM Inicial": "km_inicial",
        "Km": "km_inicial",  # Variação alternativa
        "Observação": "observacao",
        "Itens Líquido": "itens_liquido",
        "Serviços Líquido": "servicos_liquido",
        "Serv. Líquido": "servicos_liquido",  # Variação alternativa
        "Valor Total Líquido": "valor_total_liquido",
        "Valor Líquido": "valor_total_liquido",  # Variação alternativa
        "Desconto Total": "desconto_total",
        "Desc. Total": "desconto_total",  # Variação alternativa
    }

    def __init__(self):
        """Inicializa o importador."""
        self.estatisticas = {
            "empresas_criadas": 0,
            "clientes_criados": 0,
            "veiculos_criados": 0,
            "funcionarios_criados": 0,
            "ordens_criadas": 0,
            "financeiros_criados": 0,
        }

    # =========================================================================
    # Métodos de Leitura e Transformação (Pandas)
    # =========================================================================

    def ler_csv(self, caminho: str) -> pd.DataFrame:
        """
        Lê arquivo CSV com configurações otimizadas.

        Args:
            caminho: Caminho do arquivo CSV

        Returns:
            DataFrame com os dados
        """
        logger.info(f"Lendo CSV: {caminho}")

        df = pd.read_csv(
            caminho,
            skiprows=2,
            encoding="utf-8",
            dtype=str,  # Ler tudo como string para evitar erros
            na_values=["", "NA", "N/A", "null", "NULL", "None"],
            keep_default_na=True,
        )

        logger.info(f"CSV lido: {len(df)} linhas, {len(df.columns)} colunas")
        return df

    def normalizar_colunas(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Normaliza os nomes das colunas do DataFrame para os nomes padrão.

        Mapeia variações de nomes (ex: "ID O.S." -> "N° da OS").

        Args:
            df: DataFrame original

        Returns:
            DataFrame com colunas normalizadas
        """
        logger.info("Normalizando nomes de colunas...")

        # Primeiro, agrupar por nome_interno para encontrar o nome padrão
        # O nome padrão é sempre a primeira ocorrência de cada nome_interno no dicionário
        nome_padrao_por_interno = {}
        for nome_csv, nome_interno in self.COLUNAS_MAP.items():
            if nome_interno not in nome_padrao_por_interno:
                nome_padrao_por_interno[nome_interno] = nome_csv

        # Criar mapeamento de renomeação: coluna_atual -> nome_padrao
        mapeamento_renomeacao = {}
        for coluna_atual in df.columns:
            # Se a coluna existe no nosso mapeamento
            if coluna_atual in self.COLUNAS_MAP:
                nome_interno = self.COLUNAS_MAP[coluna_atual]
                nome_padrao = nome_padrao_por_interno[nome_interno]
                # Só renomear se for diferente do nome padrão
                if coluna_atual != nome_padrao:
                    mapeamento_renomeacao[coluna_atual] = nome_padrao

        # Aplicar renomeação
        if mapeamento_renomeacao:
            df = df.rename(columns=mapeamento_renomeacao)
            logger.info(f"Colunas renomeadas: {mapeamento_renomeacao}")
        else:
            logger.info("Nenhuma coluna precisou ser renomeada")

        return df

    def limpar_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Aplica limpeza geral ao DataFrame usando operações vetorizadas.

        Args:
            df: DataFrame original

        Returns:
            DataFrame limpo
        """
        logger.info("Limpando DataFrame...")

        # Normalizar nomes de colunas (trim)
        df.columns = df.columns.str.strip()

        # Aplicar transformações por tipo de coluna
        colunas_nome = ["Cliente", "Consultor", "Produtivo"]
        colunas_placa = ["Placa"]
        colunas_email = ["E-mail do Cliente"]

        for col in colunas_nome:
            if col in df.columns:
                df[col] = normalizar_nome(df[col])

        for col in colunas_placa:
            if col in df.columns:
                df[col] = normalizar_placa(df[col])

        for col in colunas_email:
            if col in df.columns:
                df[col] = normalizar_email(df[col])

        return df

    def converter_datas(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Converte todas as colunas de data.

        Args:
            df: DataFrame

        Returns:
            DataFrame com datas convertidas
        """
        logger.info("Convertendo datas...")

        colunas_data = ["Data de Entrada", "Data de Saída", "Data Encerrada"]

        for col in colunas_data:
            if col in df.columns:
                df[col] = converter_data_brasileira(df[col])

        return df

    def converter_valores_monetarios(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Converte todas as colunas de valores monetários.

        Args:
            df: DataFrame

        Returns:
            DataFrame com valores convertidos
        """
        logger.info("Convertendo valores monetários...")

        colunas_valor = [
            "Itens Líquido",
            "Serviços Líquido",
            "Valor Total Líquido",
            "Desconto Total",
        ]

        for col in colunas_valor:
            if col in df.columns:
                df[col] = converter_moeda_brasileira(df[col])

        # Converter KM Inicial para inteiro
        if "KM Inicial" in df.columns:
            df["KM Inicial"] = converter_inteiro(df["KM Inicial"])

        # Nota: Ano de Fabricação não existe no CSV, campo ficará NULL
        
        return df

    # =========================================================================
    # Métodos de Importação em Massa (psycopg2)
    # =========================================================================

    def importar_empresas_bulk(self, conn, df: pd.DataFrame) -> dict[str, int]:
        """
        Importa empresas em massa.

        Args:
            conn: Conexão psycopg2
            df: DataFrame com dados

        Returns:
            Mapeamento {codigo_empresa: id_empresa}
        """
        logger.info("Importando empresas...")

        if "Empresa" not in df.columns:
            return {}

        # Extrair empresas únicas
        empresas = extrair_unicos_nao_vazios(df, ["Empresa"])

        if empresas.empty:
            return {}

        # Preparar dados: (codigo_empresa, nome_completo, nome_curto)
        dados = [(row["Empresa"], row["Empresa"], row["Empresa"]) for _, row in empresas.iterrows()]
        
        # Verificar duplicatas
        codigos = [d[0] for d in dados]
        duplicatas = [c for c in codigos if codigos.count(c) > 1]
        if duplicatas:
            logger.warning(f"Empresas com duplicatas detectadas: {set(duplicatas)}")
            # Remover duplicatas mantendo apenas a primeira
            dados_unicos = []
            vistos = set()
            for d in dados:
                if d[0] not in vistos:
                    dados_unicos.append(d)
                    vistos.add(d[0])
            dados = dados_unicos
            logger.info(f"Duplicatas removidas. Total após limpeza: {len(dados)}")

        cursor = conn.cursor()
        try:
            # Insert em massa
            psycopg2.extras.execute_values(
                cursor,
                """
                INSERT INTO empresa (codigo_empresa, nome_completo, nome_curto)
                VALUES %s
                ON CONFLICT (codigo_empresa) DO NOTHING
                """,
                dados,
                page_size=500,
            )

            # Buscar todos os IDs
            cursor.execute("SELECT id_empresa, codigo_empresa FROM empresa")
            resultado = {row[1]: row[0] for row in cursor.fetchall()}

            self.estatisticas["empresas_criadas"] = len(dados)
            logger.info(f"Empresas importadas: {len(dados)}")

            return resultado

        finally:
            cursor.close()

    def importar_clientes_bulk(self, conn, df: pd.DataFrame) -> dict[str, int]:
        """
        Importa clientes em massa.

        Args:
            conn: Conexão psycopg2
            df: DataFrame com dados

        Returns:
            Mapeamento {nome_cliente: id_cliente}
        """
        logger.info("Importando clientes...")

        colunas = ["Cliente", "E-mail do Cliente", "Endereço", "UF"]
        colunas_existentes = [c for c in colunas if c in df.columns]

        if "Cliente" not in colunas_existentes:
            return {}

        # Extrair clientes únicos
        clientes = extrair_unicos_nao_vazios(df, colunas_existentes)

        if clientes.empty:
            return {}

        # Preparar dados
        dados = []
        for _, row in clientes.iterrows():
            # Truncar UF para 2 caracteres (limite do banco)
            uf = str(row.get("UF", "")).strip()
            if uf and uf != "nan":
                uf = uf[:2].upper()  # Máximo 2 caracteres, maiúsculas
            else:
                uf = ""
            
            dados.append((
                row.get("Cliente", ""),
                row.get("E-mail do Cliente", ""),
                row.get("Endereço", ""),
                uf,
            ))
        
        # Verificar duplicatas de nomes
        nomes = [d[0] for d in dados]
        duplicatas = [n for n in nomes if nomes.count(n) > 1]
        if duplicatas:
            logger.warning(f"Clientes com duplicatas detectadas: {len(set(duplicatas))} nomes únicos")
            logger.warning(f"Exemplos: {list(set(duplicatas))[:5]}")
            # Remover duplicatas mantendo apenas a primeira
            dados_unicos = []
            vistos = set()
            for d in dados:
                if d[0] not in vistos:
                    dados_unicos.append(d)
                    vistos.add(d[0])
            dados = dados_unicos
            logger.info(f"Duplicatas removidas. Total após limpeza: {len(dados)}")

        cursor = conn.cursor()
        try:
            # Insert em massa
            try:
                psycopg2.extras.execute_values(
                    cursor,
                    """
                    INSERT INTO cliente (nome, email, endereco, uf)
                    VALUES %s
                    ON CONFLICT (nome) DO UPDATE SET
                        email = COALESCE(NULLIF(EXCLUDED.email, ''), cliente.email),
                        endereco = COALESCE(NULLIF(EXCLUDED.endereco, ''), cliente.endereco),
                        uf = COALESCE(NULLIF(EXCLUDED.uf, ''), cliente.uf)
                    """,
                    dados,
                    page_size=500,
                )
            except Exception as e:
                # Log dos primeiros registros para debug
                logger.error(f"Erro ao importar clientes: {e}")
                logger.error(f"Amostra dos dados (primeiros 3): {dados[:3]}")
                raise

            # Buscar todos os IDs
            cursor.execute("SELECT id_cliente, nome FROM cliente")
            resultado = {row[1]: row[0] for row in cursor.fetchall()}

            self.estatisticas["clientes_criados"] = len(dados)
            logger.info(f"Clientes importados: {len(dados)}")

            return resultado

        finally:
            cursor.close()

    def importar_veiculos_bulk(
        self, conn, df: pd.DataFrame, cliente_map: dict[str, int]
    ) -> dict[str, int]:
        """
        Importa veículos em massa.

        Args:
            conn: Conexão psycopg2
            df: DataFrame com dados
            cliente_map: Mapeamento cliente -> id

        Returns:
            Mapeamento {placa: id_veiculo}
        """
        logger.info("Importando veículos...")

        if "Placa" not in df.columns:
            return {}

        # Adicionar id_cliente
        df_temp = df.copy()
        df_temp["id_cliente"] = df_temp["Cliente"].map(cliente_map)

        # Extrair veículos únicos por placa
        # Nota: Ano de Fabricação não existe no CSV
        colunas = ["Placa", "Chassi", "Marca", "Modelo", "id_cliente"]
        colunas_existentes = [c for c in colunas if c in df_temp.columns]

        veiculos = extrair_unicos_nao_vazios(df_temp, colunas_existentes)

        if veiculos.empty:
            return {}

        # Preparar dados
        dados = []
        for _, row in veiculos.iterrows():
            id_cliente = row.get("id_cliente")
            if pd.isna(id_cliente):
                id_cliente = None
            else:
                id_cliente = int(id_cliente)

            # Ano de fabricação não existe no CSV, sempre NULL
            ano = None

            dados.append((
                row.get("Placa", ""),
                row.get("Chassi", ""),
                row.get("Marca", ""),
                row.get("Modelo", ""),
                ano,
                id_cliente,
            ))
        
        # Verificar duplicatas de placas
        placas = [d[0] for d in dados]
        duplicatas = [p for p in placas if placas.count(p) > 1]
        if duplicatas:
            logger.warning(f"Veículos com duplicatas detectadas: {len(set(duplicatas))} placas únicas")
            # Remover duplicatas mantendo apenas a primeira
            dados_unicos = []
            vistos = set()
            for d in dados:
                if d[0] not in vistos:
                    dados_unicos.append(d)
                    vistos.add(d[0])
            dados = dados_unicos
            logger.info(f"Duplicatas removidas. Total após limpeza: {len(dados)}")

        cursor = conn.cursor()
        try:
            # Insert em massa
            psycopg2.extras.execute_values(
                cursor,
                """
                INSERT INTO veiculo (placa, chassi, marca, modelo, ano_fabricacao, id_cliente)
                VALUES %s
                ON CONFLICT (placa) DO UPDATE SET
                    chassi = COALESCE(NULLIF(EXCLUDED.chassi, ''), veiculo.chassi),
                    marca = COALESCE(NULLIF(EXCLUDED.marca, ''), veiculo.marca),
                    modelo = COALESCE(NULLIF(EXCLUDED.modelo, ''), veiculo.modelo)
                """,
                dados,
                page_size=500,
            )

            # Buscar todos os IDs
            cursor.execute("SELECT id_veiculo, placa FROM veiculo")
            resultado = {row[1]: row[0] for row in cursor.fetchall()}

            self.estatisticas["veiculos_criados"] = len(dados)
            logger.info(f"Veículos importados: {len(dados)}")

            return resultado

        finally:
            cursor.close()

    def importar_funcionarios_bulk(self, conn, df: pd.DataFrame) -> dict[str, int]:
        """
        Importa funcionários (consultores) em massa.

        Args:
            conn: Conexão psycopg2
            df: DataFrame com dados

        Returns:
            Mapeamento {nome_funcionario: id_funcionario}
        """
        logger.info("Importando funcionários...")

        if "Consultor" not in df.columns:
            return {}

        # Extrair consultores únicos
        consultores = extrair_unicos_nao_vazios(df, ["Consultor"])

        if consultores.empty:
            return {}

        # Preparar dados
        dados = []
        for _, row in consultores.iterrows():
            nome = row["Consultor"]
            codigo = criar_codigo_funcionario(nome)
            dados.append((codigo, nome, "CONSULTOR", True))
        
        # Verificar duplicatas de códigos
        codigos = [d[0] for d in dados]
        duplicatas = [c for c in codigos if codigos.count(c) > 1]
        if duplicatas:
            logger.warning(f"Funcionários com duplicatas detectadas: {len(set(duplicatas))} códigos únicos")
            # Remover duplicatas mantendo apenas a primeira
            dados_unicos = []
            vistos = set()
            for d in dados:
                if d[0] not in vistos:
                    dados_unicos.append(d)
                    vistos.add(d[0])
            dados = dados_unicos
            logger.info(f"Duplicatas removidas. Total após limpeza: {len(dados)}")

        cursor = conn.cursor()
        try:
            # Insert em massa
            psycopg2.extras.execute_values(
                cursor,
                """
                INSERT INTO funcionario (codigo_funcionario, nome_completo, tipo, ativo)
                VALUES %s
                ON CONFLICT (codigo_funcionario) DO NOTHING
                """,
                dados,
                page_size=500,
            )

            # Buscar todos os IDs
            cursor.execute("SELECT id_funcionario, nome_completo FROM funcionario")
            resultado = {row[1]: row[0] for row in cursor.fetchall()}

            self.estatisticas["funcionarios_criados"] = len(dados)
            logger.info(f"Funcionários importados: {len(dados)}")

            return resultado

        finally:
            cursor.close()

    def importar_ordens_bulk(
        self,
        conn,
        df: pd.DataFrame,
        empresa_map: dict[str, int],
        cliente_map: dict[str, int],
        veiculo_map: dict[str, int],
        consultor_map: dict[str, int],
    ) -> dict[str, int]:
        """
        Importa ordens de serviço em massa.

        Args:
            conn: Conexão psycopg2
            df: DataFrame com dados
            empresa_map: Mapeamento empresa -> id
            cliente_map: Mapeamento cliente -> id
            veiculo_map: Mapeamento placa -> id
            consultor_map: Mapeamento consultor -> id

        Returns:
            Mapeamento {numero_os: id_os}
        """
        logger.info("Importando ordens de serviço...")

        if "N° da OS" not in df.columns:
            logger.warning("Coluna 'N° da OS' não encontrada no DataFrame")
            return {}

        # Adicionar IDs usando map
        df_temp = df.copy()
        df_temp["id_empresa"] = df_temp["Empresa"].map(empresa_map) if "Empresa" in df.columns else None
        df_temp["id_cliente"] = df_temp["Cliente"].map(cliente_map) if "Cliente" in df.columns else None
        df_temp["id_veiculo"] = df_temp["Placa"].map(veiculo_map) if "Placa" in df.columns else None
        df_temp["id_consultor"] = df_temp["Consultor"].map(consultor_map) if "Consultor" in df.columns else None

        # Preparar dados
        dados = []
        for _, row in df_temp.iterrows():
            numero_os = str(row.get("N° da OS", "")).strip()
            if not numero_os or numero_os == "nan":
                continue

            def safe_int(val: Any) -> int | None:
                if pd.isna(val):
                    return None
                try:
                    return int(val)
                except (ValueError, TypeError):
                    return None

            def safe_str(val: Any) -> str | None:
                if pd.isna(val) or str(val).strip() in ("", "nan"):
                    return None
                return str(val).strip()

            def safe_date(val: Any):
                if pd.isna(val):
                    return None
                return val

            dados.append((
                numero_os,
                safe_int(row.get("id_empresa")),
                safe_int(row.get("id_cliente")),
                safe_int(row.get("id_veiculo")),
                safe_int(row.get("id_consultor")),
                safe_str(row.get("TMO Ref")),
                safe_str(row.get("TMO - Descrição")),
                safe_date(row.get("Data de Entrada")),
                safe_date(row.get("Data de Saída")),
                safe_date(row.get("Data Encerrada")),
                safe_int(row.get("KM Inicial")),
                safe_str(row.get("Status")),
                safe_str(row.get("Observação")),
            ))

        if not dados:
            logger.warning("Nenhuma ordem de serviço válida encontrada")
            return {}
        
        # Verificar duplicatas de números de OS
        numeros_os = [d[0] for d in dados]
        duplicatas = [n for n in numeros_os if numeros_os.count(n) > 1]
        if duplicatas:
            logger.warning(f"Ordens de serviço com duplicatas detectadas: {len(set(duplicatas))} números únicos")
            logger.warning(f"Exemplos: {list(set(duplicatas))[:5]}")
            # Remover duplicatas mantendo apenas a primeira
            dados_unicos = []
            vistos = set()
            for d in dados:
                if d[0] not in vistos:
                    dados_unicos.append(d)
                    vistos.add(d[0])
            dados = dados_unicos
            logger.info(f"Duplicatas removidas. Total após limpeza: {len(dados)}")

        cursor = conn.cursor()
        try:
            # Insert em massa
            psycopg2.extras.execute_values(
                cursor,
                """
                INSERT INTO ordem_servico (
                    numero_os, id_empresa, id_cliente, id_veiculo, id_consultor,
                    tmo_ref, tmo_descricao, data_entrada, data_saida,
                    data_encerrada, km_inicial, status, observacao
                )
                VALUES %s
                ON CONFLICT (numero_os) DO UPDATE SET
                    id_empresa = COALESCE(EXCLUDED.id_empresa, ordem_servico.id_empresa),
                    id_cliente = COALESCE(EXCLUDED.id_cliente, ordem_servico.id_cliente),
                    id_veiculo = COALESCE(EXCLUDED.id_veiculo, ordem_servico.id_veiculo),
                    id_consultor = COALESCE(EXCLUDED.id_consultor, ordem_servico.id_consultor),
                    status = COALESCE(EXCLUDED.status, ordem_servico.status),
                    data_encerrada = COALESCE(EXCLUDED.data_encerrada, ordem_servico.data_encerrada)
                """,
                dados,
                page_size=500,
            )

            # Buscar todos os IDs
            cursor.execute("SELECT id_os, numero_os FROM ordem_servico")
            resultado = {row[1]: row[0] for row in cursor.fetchall()}

            self.estatisticas["ordens_criadas"] = len(dados)
            logger.info(f"Ordens importadas: {len(dados)}")

            return resultado

        finally:
            cursor.close()

    def importar_financeiro_bulk(
        self, conn, df: pd.DataFrame, ordem_map: dict[str, int]
    ) -> None:
        """
        Importa dados financeiros em massa.

        Args:
            conn: Conexão psycopg2
            df: DataFrame com dados
            ordem_map: Mapeamento numero_os -> id_os
        """
        logger.info("Importando financeiro...")

        if "N° da OS" not in df.columns:
            return

        # Adicionar id_os
        df_temp = df.copy()
        df_temp["id_os"] = df_temp["N° da OS"].astype(str).str.strip().map(ordem_map)

        # Filtrar apenas com id_os válido
        df_temp = df_temp[df_temp["id_os"].notna()]

        if df_temp.empty:
            return

        # Preparar dados
        dados = []
        for _, row in df_temp.iterrows():
            id_os = int(row["id_os"])

            def safe_float(val: Any) -> float:
                if pd.isna(val):
                    return 0.0
                try:
                    return float(val)
                except (ValueError, TypeError):
                    return 0.0

            dados.append((
                id_os,
                safe_float(row.get("Itens Líquido", 0)),
                safe_float(row.get("Serviços Líquido", 0)),
                safe_float(row.get("Valor Total Líquido", 0)),
                safe_float(row.get("Desconto Total", 0)),
            ))
        
        # Verificar duplicatas de id_os
        ids_os = [d[0] for d in dados]
        duplicatas = [i for i in ids_os if ids_os.count(i) > 1]
        if duplicatas:
            logger.warning(f"Financeiros com duplicatas detectadas: {len(set(duplicatas))} IDs únicos")
            # Remover duplicatas mantendo apenas a primeira
            dados_unicos = []
            vistos = set()
            for d in dados:
                if d[0] not in vistos:
                    dados_unicos.append(d)
                    vistos.add(d[0])
            dados = dados_unicos
            logger.info(f"Duplicatas removidas. Total após limpeza: {len(dados)}")

        cursor = conn.cursor()
        try:
            # Debug: verificar amostra dos dados antes do insert
            logger.info(f"Preparando inserção de {len(dados)} registros financeiros")
            if dados:
                logger.info(f"Amostra dos 3 primeiros: {dados[:3]}")
            
            # Insert em massa
            psycopg2.extras.execute_values(
                cursor,
                """
                INSERT INTO financeiro_os (
                    id_os, itens_liquido, servicos_liquido,
                    valor_total_liquido, desconto_total
                )
                VALUES %s
                ON CONFLICT (id_os) DO UPDATE SET
                    itens_liquido = EXCLUDED.itens_liquido,
                    servicos_liquido = EXCLUDED.servicos_liquido,
                    valor_total_liquido = EXCLUDED.valor_total_liquido,
                    desconto_total = EXCLUDED.desconto_total
                """,
                dados,
                page_size=500,
            )

            # Verificar se foi inserido
            cursor.execute("SELECT COUNT(*) FROM financeiro_os")
            total_apos = cursor.fetchone()[0]
            logger.info(f"Total de registros em financeiro_os após insert: {total_apos}")

            self.estatisticas["financeiros_criados"] = len(dados)
            logger.info(f"Financeiros importados: {len(dados)}")

        finally:
            cursor.close()

    # =========================================================================
    # Método Principal
    # =========================================================================

    def processar_csv_otimizado(self, caminho: str, conn) -> dict:
        """
        Processa CSV com máxima performance.

        Fluxo:
        1. Leitura e transformação com Pandas
        2. Importação em massa com psycopg2
        3. Commit único no final

        Args:
            caminho: Caminho do arquivo CSV
            conn: Conexão psycopg2

        Returns:
            Dicionário com estatísticas
        """
        inicio = time.time()

        try:
            # =================================================================
            # 1. LEITURA E TRANSFORMAÇÃO (PANDAS)
            # =================================================================
            logger.info("=== INICIANDO IMPORTAÇÃO ===")

            # Ler CSV
            df = self.ler_csv(caminho)
            total_linhas = len(df)

            # Normalizar nomes de colunas (aceitar variações)
            df = self.normalizar_colunas(df)

            # Limpar dados
            df = self.limpar_dataframe(df)

            # Converter datas
            df = self.converter_datas(df)

            # Converter valores monetários
            df = self.converter_valores_monetarios(df)

            tempo_transformacao = time.time() - inicio
            logger.info(f"Transformação concluída em {tempo_transformacao:.2f}s")

            # =================================================================
            # 2. IMPORTAÇÃO EM MASSA (PSYCOPG2)
            # =================================================================
            inicio_importacao = time.time()

            # Importar entidades relacionadas primeiro
            empresa_map = self.importar_empresas_bulk(conn, df)
            cliente_map = self.importar_clientes_bulk(conn, df)
            veiculo_map = self.importar_veiculos_bulk(conn, df, cliente_map)
            consultor_map = self.importar_funcionarios_bulk(conn, df)

            # Importar ordens de serviço
            ordem_map = self.importar_ordens_bulk(
                conn, df, empresa_map, cliente_map, veiculo_map, consultor_map
            )

            # Importar financeiro
            self.importar_financeiro_bulk(conn, df, ordem_map)

            # =================================================================
            # 3. COMMIT ÚNICO
            # =================================================================
            logger.info("Iniciando commit da transação...")
            logger.info(f"Status da conexão antes do commit: closed={conn.closed}")
            conn.commit()
            logger.info("✅ COMMIT REALIZADO COM SUCESSO!")
            logger.info(f"Status da conexão após commit: closed={conn.closed}")

            tempo_importacao = time.time() - inicio_importacao
            tempo_total = time.time() - inicio

            logger.info(f"Importação concluída em {tempo_importacao:.2f}s")
            logger.info(f"Tempo total: {tempo_total:.2f}s")
            logger.info("=== IMPORTAÇÃO CONCLUÍDA ===")

            return {
                "total_linhas": total_linhas,
                "importadas": self.estatisticas["ordens_criadas"],
                "tempo_processamento": round(tempo_total, 2),
                "estatisticas": self.estatisticas.copy(),
            }

        except Exception as e:
            logger.error(f"❌ ERRO NA IMPORTAÇÃO: {e}")
            logger.error(f"Status da conexão no erro: closed={conn.closed}")
            if not conn.closed:
                logger.info("Executando ROLLBACK...")
                conn.rollback()
                logger.info("Rollback concluído")
            raise
