## Overview
This is a project which serve API for:
- upload `.md` documents to DB
- search relevant results by user query and generate answer via llm

### Document format
I use simple `.md` format files which splits document to chunks and add title in proper way

Document exmple
```markdown
---
## Production infrastructure

### Services
| name | image | repo |
|---|---|---|
| analytics-api | prod-analytics-api-v.0.1.0 | https://repo.example.com |
| analytics-webui | prod-analytics-webui-v.0.1.0 | https://repo.example.com |

### Nodes
We deploy our services to docker swarm nodes
| node | ip | comment |
|---|---|---|
| node-1 | 10.10.10.134 | node based on Ubuntu 22.04 |
| node-2 | 10.10.10.140 | node based on Debian 12 |
| node-5 | 10.10.10.156 | node based on Debian 12 |

## Dev infrastructure

### Services
| name | image | repo |
|---|---|---|
| analytics-api | dev-analytics-api-v.0.1.0 | https://repo.example.com |
| analytics-webui | dev-analytics-webui-v.0.1.0 | https://repo.example.com |


### Nodes
We deploy our services to docker swarm nodes
| node | ip | comment |
|---|---|---|
| node-4 | 10.10.10.144 | node based on Debian 12 |
```

This document will be parsed to chunks like
```markdown
---
Production infrastructure

### Services
| name | image | repo |
|---|---|---|
| analytics-api | prod-analytics-api-v.0.1.0 | https://repo.example.com |
| analytics-webui | prod-analytics-webui-v.0.1.0 | https://repo.example.com |

---
Production infrastructure

### Nodes
We deploy our services to docker swarm nodes
| node | ip | comment |
|---|---|---|
| node-1 | 10.10.10.134 | node based on Ubuntu 22.04 |
| node-2 | 10.10.10.140 | node based on Debian 12 |
| node-5 | 10.10.10.156 | node based on Debian 12 |

---
Dev infrastructure
### Services
| name | image | repo |
|---|---|---|
| analytics-api | dev-analytics-api-v.0.1.0 | https://repo.example.com |
| analytics-webui | dev-analytics-webui-v.0.1.0 | https://repo.example.com |

---
Dev infrastructure

### Nodes
We deploy our services to docker swarm nodes
| node | ip | comment |
|---|---|---|
| node-4 | 10.10.10.144 | node based on Debian 12 |
```

## Quick Start (Docker)
```bash
# Start all services (PostgreSQL, Ollama, api)
make up
```

## Development

### Local run
```bash
cp env.template .env

# Start local infa
make up_local_infra

# start api service
make up_local_app
```
