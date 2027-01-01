# Diagrama de casos de uso

```mermaid
flowchart LR
    pessoa["«ator»<br/>Membro da equipe de logística"]
    subgraph sistema["Gestão de Tarefas"]
        cadastro([Cadastrar tarefa])
        lista([Consultar quadro])
        edicao([Editar tarefa])
        mover([Mover tarefa entre colunas])
        exclusao([Excluir tarefa])
    end
    pessoa --- cadastro
    pessoa --- lista
    pessoa --- edicao
    pessoa --- mover
    pessoa --- exclusao
```

A consulta mostra as tarefas nas colunas **A Fazer**, **Em Progresso** e **Concluído**. A edição abre o formulário do cartão sobre o quadro e permite alterar título, descrição, status e prioridade. Arrastar o cartão ou usar **Mover** altera apenas o status. Ao usar o **+** de uma coluna, o formulário de cadastro já abre com o status correspondente.
