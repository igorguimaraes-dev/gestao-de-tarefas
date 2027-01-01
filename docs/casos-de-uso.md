# Diagrama de casos de uso

```mermaid
flowchart LR
    pessoa["«ator»<br/>Membro da equipe de logística"]
    subgraph sistema["Gestão de Tarefas"]
        cadastro([Cadastrar tarefa])
        lista([Listar tarefas])
        edicao([Editar tarefa])
        exclusao([Excluir tarefa])
    end
    pessoa --- cadastro
    pessoa --- lista
    pessoa --- edicao
    pessoa --- exclusao
```

A edição permite mudar os dados da tarefa, seu status e sua prioridade. A prioridade também pode ser definida no cadastro e aparece na listagem.
