# IoT Sensor API

Sistema distribuído para simulação, coleta, armazenamento e visualização de leituras de sensores IoT. O projeto é composto por três módulos integrados via HTTP/REST e JSON:

1. **Simulador de Sensores IoT (`simulator/`)**: gera e envia periodicamente leituras de temperatura, umidade, luminosidade e movimento.
2. **API REST (`api/`)**: recebe, valida e persiste as leituras em um banco de dados SQLite, além de disponibilizar endpoints de consulta e servir o dashboard.
3. **Dashboard Web (`dashboard/`)**: consome os endpoints da API em tempo real para exibir cards de última leitura, gráfico temporal e histórico recente.

---

## Estrutura do Projeto

```text
iot-sensor-api/
├── api/
│   ├── alembic/                  # Migrações de esquema do banco (Alembic)
│   ├── alembic.ini               # Configuração do Alembic
│   ├── config.py                 # Caminho padrão do SQLite e variável DATABASE_URL
│   ├── database.py               # Engine, sessão SQLAlchemy e operações de leitura/escrita
│   ├── main.py                   # Aplicação FastAPI, CORS e serving do dashboard
│   ├── models.py                 # Modelo ORM SensorReading (tabela sensor_readings)
│   ├── routes.py                 # Endpoints REST (/api/sensor/data e /api/sensor/data/latest)
│   └── schemas.py                # Schemas Pydantic de entrada/saída e normalização de value
├── dashboard/
│   ├── index.html                # Estrutura da interface web
│   ├── app.js                    # Consumo da API (fetch), polling, cards, gráfico e tabela
│   └── styles.css                # Estilização responsiva em tema escuro
├── simulator/
│   ├── main.py                   # Loop de envio HTTP POST, logs e encerramento (Ctrl+C)
│   └── sensors.py                # Configuração dos 4 sensores e geração de leituras ISO 8601
├── requirements.txt              # Dependências Python do projeto
└── README.md
```

---

## Tecnologias Utilizadas

- **Simulador:** Python 3.10+ (biblioteca padrão: `urllib`, `json`, `datetime`, `dataclasses`, `random`)
- **API REST:** FastAPI, Uvicorn e Pydantic
- **Persistência:** SQLite, SQLAlchemy ORM e Alembic
- **Dashboard:** HTML5, CSS3, JavaScript (Fetch API) e Chart.js

---

## Pré-requisitos

- **Python 3.10 ou superior**
- Conexão com a internet apenas para carregar o **Chart.js** via CDN no navegador (o restante do dashboard funciona offline)

---

## Como Executar

### 1. Instalar as dependências

A partir da raiz do projeto (recomendado usar um ambiente virtual):

```powershell
python -m pip install -r requirements.txt
```

### 2. Criar o banco de dados (migrações Alembic)

A API usa SQLAlchemy sobre SQLite (`api/sensors.db`) e não cria tabelas automaticamente ao iniciar. Aplique a migração inicial:

```powershell
python -m alembic -c api/alembic.ini upgrade head
```

### 3. Iniciar a API e o Dashboard (porta `8080`)

```powershell
python -m uvicorn main:app --app-dir api --port 8080 --reload
```

O backend e o dashboard são servidos pelo mesmo processo na porta `8080`:

- **Dashboard:** `http://localhost:8080`
- **Documentação interativa (Swagger):** `http://localhost:8080/docs`

### 4. Iniciar o Simulador de Sensores

Com a API rodando no primeiro terminal, abra um **segundo terminal** na raiz do projeto e execute:

```powershell
python .\simulator\main.py
```

O simulador exibirá no console o status (`[OK]` ou `[ERRO]`) de cada envio. Para encerrar a execução com segurança, pressione `Ctrl+C`.

---

## Simulador de Sensores

O simulador envia leituras periódicas (a cada `3.0` segundos por padrão) para `http://localhost:8080/api/sensor/data` com `Content-Type: application/json`.

| `sensorId` | `type` | Faixa / Valores simulados | Unidade |
| :--- | :--- | :--- | :--- |
| `temp-01` | `temperature` | `18.0` a `32.0` | °C |
| `hum-01` | `humidity` | `35.0` a `85.0` | % |
| `lum-01` | `luminosity` | `50` a `1000` | lux |
| `mot-01` | `motion` | `false` / `true` | booleano |

### Exemplo de payload enviado

```json
{
  "sensorId": "temp-01",
  "type": "temperature",
  "value": 24.7,
  "timestamp": "2026-11-30T22:15:20-03:00"
}
```

### Variáveis de ambiente opcionais

| Variável | Padrão | Descrição |
| :--- | :--- | :--- |
| `SENSOR_API_URL` | `http://localhost:8080/api/sensor/data` | URL de destino das requisições `POST` do simulador |
| `SIMULATOR_INTERVAL` | `3.0` | Intervalo em segundos entre os ciclos de envio |
| `DATABASE_URL` | `sqlite:///.../api/sensors.db` | URL de conexão SQLAlchemy para apontar para outro banco |

---

## Endpoints da API

### `POST /api/sensor/data`
Recebe e armazena uma leitura de sensor (retorna HTTP `201 Created`).
- Valida os campos `sensorId`, `type`, `value` e `timestamp`.
- Normaliza `value` para número (`float`), convertendo valores booleanos (`true`/`false`) para `1.0`/`0.0`.
- Persiste `sensorId`, `value` e `timestamp` na tabela `sensor_readings` (`type` não é armazenado).

### `GET /api/sensor/data`
Retorna as leituras mais recentes em ordem decrescente de `id`.
- Parâmetros de query opcionais:
  - `limit`: quantidade máxima de registros (`1` a `1000`, padrão `100`)
  - `sensorId`: filtra leituras de um sensor específico (ex.: `?sensorId=temp-01&limit=20`)

### `GET /api/sensor/data/latest`
Retorna a última leitura registrada para cada sensor.

---

## Dashboard Web

Acessível em `http://localhost:8080`, o dashboard consome a API via `fetch` com atualização automática a cada **3 segundos** (além de botão manual **Atualizar agora**) e apresenta:

- **Indicador de status da API:** mostra se a API na porta `8080` está online ou offline.
- **Cards de última leitura:** valor mais recente e horário formatado (`pt-BR`) para cada sensor (exibindo *"Movimento detectado"* / *"Sem movimento"* para `mot-01`).
- **Gráfico de evolução temporal:** gráfico de linhas (Chart.js) com as últimas 12 leituras de Temperatura (°C) e Umidade (%).
- **Tabela de leituras recentes:** listagem das 30 leituras mais recentes armazenadas no banco.

---

## Banco de Dados e Migrações (Alembic)

O banco SQLite padrão é armazenado em `api/sensors.db` com a tabela `sensor_readings`:

| Coluna | Tipo | Restrições |
| :--- | :--- | :--- |
| `id` | `INTEGER` | Primary Key, Autoincrement |
| `sensorId` | `TEXT` | `NOT NULL` |
| `value` | `REAL` | `NOT NULL` |
| `timestamp` | `TEXT` | `NOT NULL` |

### Banco existente (legado)

Para um banco existente criado pela versão anterior da API, cujo esquema já contém a tabela `sensor_readings` com as colunas `id`, `sensorId`, `value` e `timestamp`, registre a revisão inicial sem recriar a tabela nem apagar os dados:

```powershell
python -m alembic -c api/alembic.ini stamp head
```

Use `stamp head` somente se o esquema existente corresponder à revisão inicial.

### Criar novas migrações

Após alterar os modelos em `api/models.py`, gere e aplique uma nova migração:

```powershell
python -m alembic -c api/alembic.ini revision --autogenerate -m "descricao da alteracao"
python -m alembic -c api/alembic.ini upgrade head
```

É possível apontar para outro banco definindo `DATABASE_URL` e instalando o driver SQLAlchemy correspondente.
