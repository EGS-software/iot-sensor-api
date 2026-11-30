# IoT Sensor API

## Banco de dados

A API usa SQLAlchemy sobre SQLite por padrão. O esquema do arquivo `api/sensors.db` é gerenciado pelo Alembic; a aplicação não cria tabelas ao iniciar.

Instale as dependências e aplique as migrações em um banco novo:

```powershell
python -m pip install -r api/requirements.txt
python -m alembic -c api/alembic.ini upgrade head
python -m uvicorn main:app --app-dir api --reload
```

Para abrir o dashboard, em outro terminal execute:

```powershell
python -m http.server 5500 --directory dashboard
```

Depois acesse `http://localhost:5500`. O dashboard consulta a API em `http://localhost:8000`.

Para enviar leituras do simulador, deixe a API rodando no primeiro terminal e inicie o simulador em um segundo terminal:

```powershell
python .\simulator\main.py
```

O simulador usa `http://localhost:8000/api/sensor/data` por padrão. Para usar outro endereço, defina `SENSOR_API_URL`.

Para um banco existente criado pela versão anterior da API, cujo esquema já contém a tabela `sensor_readings` com as colunas `id`, `sensorId`, `value` e `timestamp`, registre a revisão inicial sem recriar a tabela nem apagar os dados:

```powershell
python -m alembic -c api/alembic.ini stamp head
```

Use `stamp head` somente se o esquema existente corresponder à revisão inicial. Para criar uma migração após alterar os modelos, execute:

```powershell
python -m alembic -c api/alembic.ini revision --autogenerate -m "descricao da alteracao"
python -m alembic -c api/alembic.ini upgrade head
```

É possível apontar para outro banco definindo `DATABASE_URL` e instalando o driver SQLAlchemy correspondente.