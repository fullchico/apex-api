-- ============================================
-- MODELAGEM DO BANCO DE DADOS
-- Sistema de Gestão de Ordens de Serviço
-- ============================================

-- Criar schema
CREATE SCHEMA IF NOT EXISTS os_schema;
SET search_path TO os_schema;

-- ============================================
-- TABELA: EMPRESA
-- ============================================
CREATE TABLE empresa (
    id_empresa SERIAL PRIMARY KEY,
    codigo_empresa VARCHAR(50) UNIQUE NOT NULL,
    nome_completo VARCHAR(255) NOT NULL,
    nome_curto VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_empresa_codigo ON empresa(codigo_empresa);

-- ============================================
-- TABELA: FUNCIONARIO
-- ============================================
CREATE TABLE funcionario (
    id_funcionario SERIAL PRIMARY KEY,
    codigo_funcionario VARCHAR(50) UNIQUE NOT NULL,
    nome_completo VARCHAR(255) NOT NULL,
    tipo VARCHAR(50),
    ativo BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_funcionario_codigo ON funcionario(codigo_funcionario);
CREATE INDEX idx_funcionario_tipo ON funcionario(tipo);

-- ============================================
-- TABELA: CLIENTE
-- ============================================
CREATE TABLE cliente (
    id_cliente SERIAL PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    endereco TEXT,
    uf VARCHAR(2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_cliente_nome ON cliente(nome);

-- ============================================
-- TABELA: VEICULO
-- ============================================
CREATE TABLE veiculo (
    id_veiculo SERIAL PRIMARY KEY,
    id_cliente INTEGER REFERENCES cliente(id_cliente),
    placa VARCHAR(20),
    chassi VARCHAR(50),
    marca VARCHAR(100),
    modelo VARCHAR(255),
    ano_fabricacao INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_veiculo_placa ON veiculo(placa);
CREATE INDEX idx_veiculo_chassi ON veiculo(chassi);
CREATE INDEX idx_veiculo_cliente ON veiculo(id_cliente);

-- ============================================
-- TABELA: ORDEM_SERVICO
-- ============================================
CREATE TABLE ordem_servico (
    id_os SERIAL PRIMARY KEY,
    numero_os VARCHAR(50) UNIQUE NOT NULL,
    id_empresa INTEGER REFERENCES empresa(id_empresa),
    id_cliente INTEGER REFERENCES cliente(id_cliente),
    id_veiculo INTEGER REFERENCES veiculo(id_veiculo),
    id_consultor INTEGER REFERENCES funcionario(id_funcionario),
    tmo_ref VARCHAR(50),
    tmo_descricao VARCHAR(255),
    data_entrada TIMESTAMP,
    data_saida TIMESTAMP,
    data_encerrada TIMESTAMP,
    km_inicial INTEGER,
    status VARCHAR(50),
    observacao TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_os_numero ON ordem_servico(numero_os);
CREATE INDEX idx_os_empresa ON ordem_servico(id_empresa);
CREATE INDEX idx_os_cliente ON ordem_servico(id_cliente);
CREATE INDEX idx_os_data_entrada ON ordem_servico(data_entrada);

-- ============================================
-- TABELA: ITEM_OS (Peças)
-- ============================================
CREATE TABLE item_os (
    id_item SERIAL PRIMARY KEY,
    id_os INTEGER REFERENCES ordem_servico(id_os) ON DELETE CASCADE,
    descricao VARCHAR(255),
    valor_bruto DECIMAL(15,2),
    desconto_valor DECIMAL(15,2),
    valor_liquido DECIMAL(15,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_item_os ON item_os(id_os);

-- ============================================
-- TABELA: SERVICO_OS
-- ============================================
CREATE TABLE servico_os (
    id_servico SERIAL PRIMARY KEY,
    id_os INTEGER REFERENCES ordem_servico(id_os) ON DELETE CASCADE,
    descricao VARCHAR(255),
    valor_bruto DECIMAL(15,2),
    desconto_valor DECIMAL(15,2),
    valor_liquido DECIMAL(15,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_servico_os ON servico_os(id_os);

-- ============================================
-- TABELA: FINANCEIRO_OS
-- ============================================
CREATE TABLE financeiro_os (
    id_financeiro SERIAL PRIMARY KEY,
    id_os INTEGER REFERENCES ordem_servico(id_os) ON DELETE CASCADE,
    itens_liquido DECIMAL(15,2),
    servicos_liquido DECIMAL(15,2),
    valor_total_liquido DECIMAL(15,2),
    desconto_total DECIMAL(15,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_os_financeiro UNIQUE(id_os)
);

CREATE INDEX idx_financeiro_os ON financeiro_os(id_os);

-- ============================================
-- TABELA: GARANTIA_OS
-- ============================================
CREATE TABLE garantia_os (
    id_garantia SERIAL PRIMARY KEY,
    id_os INTEGER REFERENCES ordem_servico(id_os) ON DELETE CASCADE,
    numero_contrato VARCHAR(50),
    tipo_garantia VARCHAR(100),
    data_autorizacao TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_os_garantia UNIQUE(id_os)
);

CREATE INDEX idx_garantia_os ON garantia_os(id_os);

-- ============================================
-- TRIGGER PARA AUDITORIA
-- ============================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_empresa_updated_at BEFORE UPDATE ON empresa
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_funcionario_updated_at BEFORE UPDATE ON funcionario
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_cliente_updated_at BEFORE UPDATE ON cliente
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_veiculo_updated_at BEFORE UPDATE ON veiculo
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_ordem_servico_updated_at BEFORE UPDATE ON ordem_servico
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- COMENTÁRIOS
-- ============================================
COMMENT ON TABLE empresa IS 'Cadastro de empresas/concessionárias';
COMMENT ON TABLE funcionario IS 'Cadastro de funcionários';
COMMENT ON TABLE cliente IS 'Cadastro de clientes';
COMMENT ON TABLE veiculo IS 'Cadastro de veículos';
COMMENT ON TABLE ordem_servico IS 'Ordens de serviço';
COMMENT ON TABLE financeiro_os IS 'Dados financeiros das OS';

COMMIT;