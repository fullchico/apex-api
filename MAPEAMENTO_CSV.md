# Mapeamento Completo do CSV para Banco de Dados

## Estrutura do Arquivo CSV

**Formato:**
- Linha 1: Título "O.S. Fechadas"
- Linha 2: Data de geração
- Linha 3: Nomes das colunas (headers)
- Linha 4+: Dados

**Encoding:** UTF-8  
**Separador:** Vírgula (,)

---

## Mapeamento de Colunas

### 1. EMPRESA
| Coluna CSV | Tabela/Campo | Tipo | Observações |
|------------|--------------|------|-------------|
| `Empresa` | `empresa.codigo_empresa` | VARCHAR(50) | Chave única. Ex: "503 - YAMAHA PACO LUMIAR" |
| `Empresa Nome Competo` | `empresa.nome_completo` | VARCHAR(255) | Nome completo da empresa |
| `Empresa` | `empresa.nome_curto` | VARCHAR(100) | Mesmo valor do código |

**Constraint:** `UNIQUE (codigo_empresa)`

---

### 2. CLIENTE
| Coluna CSV | Tabela/Campo | Tipo | Observações |
|------------|--------------|------|-------------|
| `Cliente` | `cliente.nome` | VARCHAR(255) | Chave única |
| `E-mail` | `cliente.email` | VARCHAR(255) | Opcional |
| `Endereço` | `cliente.endereco` | TEXT | Opcional |
| `UF. Cliente` | `cliente.uf` | VARCHAR(2) | Sigla do estado. Truncado para 2 chars |

**Constraint:** `UNIQUE (nome)`

---

### 3. VEÍCULO
| Coluna CSV | Tabela/Campo | Tipo | Observações |
|------------|--------------|------|-------------|
| `Placa` | `veiculo.placa` | VARCHAR(20) | Chave única. Pode estar vazia |
| `Chassi` | `veiculo.chassi` | VARCHAR(50) | Opcional |
| `Marca do Veiculo` | `veiculo.marca` | VARCHAR(100) | Ex: "YAMAHA" |
| `Modelo` | `veiculo.modelo` | VARCHAR(255) | Ex: "FACTOR 150 DX" |
| `Km` | `veiculo.ano_fabricacao` | INTEGER | ❌ PROBLEMA: Km não é ano! |
| `Cliente` | `veiculo.id_cliente` | FK | Relacionamento |

**Constraint:** `UNIQUE (placa)` ou `PRIMARY KEY`

⚠️ **ATENÇÃO:** O CSV não tem coluna "Ano de Fabricação", mas tem "Km". Atualmente está mapeado incorretamente!

---

### 4. FUNCIONÁRIO (Consultor)
| Coluna CSV | Tabela/Campo | Tipo | Observações |
|------------|--------------|------|-------------|
| `Consultor` | `funcionario.nome_completo` | VARCHAR(255) | Nome do consultor |
| *gerado* | `funcionario.codigo_funcionario` | VARCHAR(50) | Gerado a partir do nome |
| *fixo* | `funcionario.tipo` | VARCHAR(50) | Sempre "CONSULTOR" |
| *fixo* | `funcionario.ativo` | BOOLEAN | Sempre TRUE |

**Constraint:** `UNIQUE (codigo_funcionario)`

---

### 5. ORDEM DE SERVIÇO
| Coluna CSV | Tabela/Campo | Tipo | Observações |
|------------|--------------|------|-------------|
| `ID O.S.` | `ordem_servico.numero_os` | VARCHAR(50) | Chave única. Ex: "4" |
| `Empresa` | `ordem_servico.id_empresa` | FK | Relacionamento |
| `Cliente` | `ordem_servico.id_cliente` | FK | Relacionamento |
| `Placa` | `ordem_servico.id_veiculo` | FK | Relacionamento |
| `Consultor` | `ordem_servico.id_consultor` | FK | Relacionamento |
| `TMO Ref.` | `ordem_servico.tmo_ref` | VARCHAR(50) | Ex: "REV05Y" |
| `TMO Descrição` | `ordem_servico.tmo_descricao` | VARCHAR(255) | Ex: "Revisao 5000km" |
| `Entrada` | `ordem_servico.data_entrada` | DATETIME | Formato: DD/MM/YYYY HH: |
| `Saída` | `ordem_servico.data_saida` | DATETIME | Formato: DD/MM/YYYY HH: |
| `Encerrada` | `ordem_servico.data_encerrada` | DATETIME | Formato: DD/MM/YYYY |
| `Km` | `ordem_servico.km_inicial` | INTEGER | Quilometragem |
| `Status DEPS` | `ordem_servico.status` | VARCHAR(50) | Ex: "Nao Integrado" |
| `Observação` | `ordem_servico.observacao` | TEXT | Campo "Observação" no CSV |

**Constraint:** `UNIQUE (numero_os)`

---

### 6. FINANCEIRO
| Coluna CSV | Tabela/Campo | Tipo | Observações |
|------------|--------------|------|-------------|
| `ID O.S.` | `financeiro_os.id_os` | FK | Relacionamento 1:1 |
| `Itens Líquido` | `financeiro_os.itens_liquido` | DECIMAL(15,2) | Formato: "82,95" |
| `Serv. Líquido` | `financeiro_os.servicos_liquido` | DECIMAL(15,2) | Formato: "25,05" |
| `Valor Líquido` | `financeiro_os.valor_total_liquido` | DECIMAL(15,2) | Total |
| `Desc. Total` | `financeiro_os.desconto_total` | DECIMAL(15,2) | Formato: "14,64" |

**Constraint:** `UNIQUE (id_os)`

---

## Colunas do CSV NÃO Utilizadas

As seguintes colunas existem no CSV mas **não são importadas** para o banco:

- Empresa Nome Competo
- Produtivo
- Tempo Pago
- Número Os Fabrica
- Nº Dav.
- NotasPecas
- NotasServicos
- Tipo
- Tipo O.S Fabrica
- Tipo Toyota
- Orig., Lib., Imob.
- Setor Venda
- MVS
- Vendedor Balcão
- Prisma
- Data da Venda, Data Canc.
- Emissão, Prometida
- Data Manif. Prazo, Validade, Prazo Fechamento
- Itens Bruto, Itens Desc. %, Desc. Itens
- Serviços Bruto, Srv Desc. %, Desc. Serv.
- Andamento, Tipo Preço
- Diferencial, Especial Grupo, Atendente
- Tot. Serv. Terc., Tot. Serv. (-) Terc.
- Painel de Funilaria, Seguradora, Franquia, etc.
- Recepcionista, Consultor Nome
- Notas

---

## Problemas Identificados

### ❌ 1. Campo "Ano de Fabricação"
- **Problema:** CSV tem coluna "Km" mapeada para `veiculo.ano_fabricacao`
- **Solução:** Remover esse mapeamento ou buscar o ano correto no CSV

### ⚠️ 2. Duplicatas
- **Problema:** CSV tem 5851 linhas mas apenas 4328 ordens únicas (807 duplicatas)
- **Solução:** Sistema remove duplicatas mantendo primeira ocorrência

### ⚠️ 3. Placas Vazias
- **Problema:** Alguns veículos não têm placa
- **Solução:** Sistema aceita placas vazias

---

## Fluxo de Importação

```
1. LER CSV (skiprows=2)
2. NORMALIZAR COLUNAS (renomear variações)
3. LIMPAR DADOS (trim, title case, etc)
4. CONVERTER DATAS (DD/MM/YYYY -> datetime)
5. CONVERTER VALORES (R$ 1.234,56 -> 1234.56)
6. IMPORTAR EMPRESAS (bulk insert)
7. IMPORTAR CLIENTES (bulk insert)
8. IMPORTAR VEÍCULOS (bulk insert com id_cliente)
9. IMPORTAR FUNCIONÁRIOS (bulk insert)
10. IMPORTAR ORDENS (bulk insert com FKs)
11. IMPORTAR FINANCEIRO (bulk insert com id_os)
12. COMMIT ÚNICO
```

---

## Performance

**Resultados com 5851 linhas:**
- Transformação (Pandas): ~0.08s
- Importação (psycopg2): ~1.22s
- **Total: ~1.30s**
- **Velocidade: ~3.326 linhas/segundo**

**Registros importados:**
- 16 empresas
- 2875 clientes
- 2634 veículos
- 52 funcionários
- 4328 ordens de serviço (após remover 807 duplicatas)
- 4328 registros financeiros
