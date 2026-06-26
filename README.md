# M9 — CRUD de Secretarias

## Responsabilidade

Gerenciar o cadastro das secretarias e órgãos municipais que atuam como destinos no roteamento de denúncias.

Este módulo é a base de configuração que sustenta o funcionamento do **M5 (Roteamento)**: sem secretarias cadastradas e atualizadas, o encaminhamento automático não opera corretamente.

### O que o gestor municipal pode fazer

- Cadastrar novas secretarias com nome, sigla, categorias atendidas e contatos de notificação
- Editar dados de secretarias existentes
- Desativar órgãos sem perder o histórico (soft delete)
- Gerenciar os canais de alerta consumidos pelo M6 (Notificações)

> A desativação é sempre um **soft delete** — o registro é preservado para rastreabilidade dos encaminhamentos históricos.

---

## Posição na Arquitetura

```
M8 (Interface Web)
       │
       ▼ chamada direta (REST)
  ┌─────────┐
  │   M9    │  ◄── sem eventos de mensageria
  │ Secretarias │
  └─────────┘
       │
       ├──► M5 (Roteamento) — consulta quais órgãos existem e suas categorias
       └──► M6 (Notificações) — consulta contatos de alerta das secretarias
```

- **Consome:** nenhum evento de mensageria; opera por chamadas diretas da interface (M8)
- **Publica:** nenhum evento; expõe dados via API REST para M5 e M6

---

## Stack

| Componente | Tecnologia |
|------------|-----------|
| API        | Python (FastAPI) |
| Banco      | PostgreSQL |
| Container  | Docker + Docker Compose |

---

## Banco de Dados

**PostgreSQL** — cadastro de secretarias, categorias atendidas e contatos de notificação.

### Modelo principal

```
secretarias
├── id            UUID PK
├── nome          VARCHAR
├── sigla         VARCHAR
├── categorias    TEXT[]        -- categorias de denúncia atendidas
├── contatos      JSONB         -- canais de alerta (e-mail, webhook, etc.)
├── ativo         BOOLEAN       -- soft delete
├── criado_em     TIMESTAMP
└── atualizado_em TIMESTAMP
```

---

## Endpoints da API

| Método | Rota | Descrição |
|--------|------|-----------|
| `GET` | `/secretarias` | Lista todas as secretarias ativas |
| `GET` | `/secretarias/{id}` | Retorna uma secretaria pelo ID |
| `POST` | `/secretarias` | Cadastra nova secretaria |
| `PUT` | `/secretarias/{id}` | Atualiza dados de uma secretaria |
| `DELETE` | `/secretarias/{id}` | Desativa uma secretaria (soft delete) |
| `GET` | `/secretarias/categoria/{categoria}` | Lista secretarias que atendem determinada categoria |

---

## Como executar

### Pré-requisitos

- Docker e Docker Compose instalados

### Subir o módulo isolado

```bash
docker compose up --build
```

A API ficará disponível em `http://localhost:8009`.

### Subir junto com o sistema completo

Este módulo faz parte do `docker-compose` raiz da infra. Para subir tudo:

```bash
# Na raiz do projeto prisma-infra
docker compose up
```

---

## Variáveis de ambiente

| Variável | Descrição | Padrão |
|----------|-----------|--------|
| `DATABASE_URL` | URL de conexão com o PostgreSQL | `postgresql://user:pass@db-m9:5432/secretarias` |
| `PORT` | Porta em que a API sobe | `8009` |

---

## Relação com outros módulos

| Módulo | Relação |
|--------|---------|
| M5 — Roteamento | Consulta M9 para saber quais secretarias existem e quais categorias cada uma atende |
| M6 — Notificações | Consulta M9 para obter os contatos de alerta de cada secretaria |
| M8 — Interface Web | Chama M9 diretamente para exibir e editar o cadastro de secretarias |

---

## Contexto do projeto

O sistema completo é composto por 9 módulos que tratam denúncias cidadãs do Conecta Recife de forma automatizada e distribuída:

```
M1 Ingestão → M2 Classificação (NLP) → M3 Priorização
                    │                         │
              M4 Recorrência ─────────────────┘
                                              │
                                        M5 Roteamento ──► M9 Secretarias (este módulo)
                                              │
                                        M6 Notificações
                                              │
                                        M7 Analytics (CQRS)
                                              │
                                        M8 Interface Web
```

Comunicação entre módulos: **RabbitMQ** (assíncrona via eventos).  
M9 é exceção: opera apenas via API REST síncrona, sem mensageria.
