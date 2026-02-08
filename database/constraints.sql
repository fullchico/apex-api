-- =============================================================================
-- Constraints necessárias para o funcionamento do upload CSV
-- Execute este script no banco de dados antes de usar o endpoint de upload
-- =============================================================================

-- Definir schema
SET search_path TO os_schema, public;

-- =============================================================================
-- Constraints UNIQUE (necessárias para ON CONFLICT funcionar)
-- =============================================================================

-- Empresa: codigo_empresa deve ser único
ALTER TABLE empresa
ADD CONSTRAINT empresa_codigo_unique UNIQUE (codigo_empresa);

-- Cliente: nome deve ser único (para evitar duplicatas)
ALTER TABLE cliente
ADD CONSTRAINT cliente_nome_unique UNIQUE (nome);

-- Veículo: placa deve ser única
ALTER TABLE veiculo
ADD CONSTRAINT veiculo_placa_unique UNIQUE (placa);

-- Funcionário: codigo_funcionario deve ser único
ALTER TABLE funcionario
ADD CONSTRAINT funcionario_codigo_unique UNIQUE (codigo_funcionario);

-- Ordem de Serviço: numero_os deve ser único
ALTER TABLE ordem_servico
ADD CONSTRAINT ordem_servico_numero_unique UNIQUE (numero_os);

-- Financeiro OS: id_os deve ser único (1:1 com ordem_servico)
ALTER TABLE financeiro_os
ADD CONSTRAINT financeiro_os_id_os_unique UNIQUE (id_os);

-- =============================================================================
-- Verificar constraints criadas
-- =============================================================================

SELECT
    tc.table_name,
    tc.constraint_name,
    tc.constraint_type
FROM information_schema.table_constraints tc
WHERE tc.table_schema = 'os_schema'
AND tc.constraint_type IN ('UNIQUE', 'PRIMARY KEY')
ORDER BY tc.table_name, tc.constraint_type;
