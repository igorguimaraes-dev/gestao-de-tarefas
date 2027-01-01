# Diagrama de classes

```mermaid
classDiagram
    class Tarefa {
        +int id
        +str titulo
        +str descricao
        +str status
        +str prioridade
    }
```

`Tarefa` representa um registro do banco SQLite. As rotas Flask são funções que leem ou alteram esses registros.
