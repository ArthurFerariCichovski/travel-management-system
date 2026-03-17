# Relatório Geral do Sistema de Viagens

## 1. Propósito do documento
Este relatório descreve como o código está estruturado, quais responsabilidades cada módulo assume e de que forma o projeto satisfaz os critérios avaliativos de cadastros, registros, relatórios e conceitos avançados de orientação a objetos.

## 2. Arquitetura em camadas
O projeto segue uma divisão nítida de responsabilidades:

- **Domínio (`entidade/`)** – contém as classes que representam pessoas, viagens, reservas, itinerários, transportes e pagamentos. As entidades aplicam invariantes no `__post_init__` e expõem fábricas `from_strings` para converter entradas textuais em tipos fortes. `Pessoa` e `Viagem`, por exemplo, validam identificadores, datas e preços antes de aceitar instâncias em memória.
- **Controle (`controlador/`)** – coordena fluxos de uso, consulta as telas e manipula coleções de entidades em memória. Cada controlador concentra os verbos de CRUD e regras específicas, como o vínculo entre reservas e viagens ou a redistribuição de participantes.
- **Apresentação (`tela/`)** – fornece menus e coleta entradas. Os controladores transformam objetos em dicionários simples para manter as entidades encapsuladas (as telas não manipulam diretamente os modelos).
- **Persistência (`persistencia/datastore.py`)** – serializa o estado para JSON e reconstrói todo o grafo de objetos, reutilizando as fábricas das entidades e preservando relacionamentos entre viagens, participantes, reservas e pagamentos.
- **Ponto de entrada (`main.py`/`controlador_sistema.py`)** – instancia e injeta todas as dependências, oferecendo um menu principal que direciona o usuário para cada fluxo do sistema e para as operações de salvar/carregar dados.

## 3. Modelagem orientada a objetos
### 3.1 Entidades principais
- `Pessoa` deriva de `ValidadorAbstrato`, higieniza dados, valida CPF/Passaporte e garante maioridade. A fábrica `from_strings` converte datas para `datetime.date`, permitindo persistência textual sem perder segurança de tipos.
- `Viagem` centraliza o período do roteiro, mantém participantes e reservas e valida consistência de datas e preços. O método `from_strings` cria viagens a partir de texto e a classe provê operações para adicionar/remover participantes ou reservas com verificação de duplicidade.
- `ReservaHospedagem`, `ItinerarioDia`, `Trecho`, `CompraTrecho` e `Passeio` reforçam regras de domínio (período da viagem, sobreposição de horários, integridade de dados), compondo o cenário completo da excursão.

### 3.2 Relacionamentos (associação, agregação e composição)
- **Associação** – `ReservaHospedagem` mantém referências a `Viagem` e `Pessoa`, exigindo que o responsável esteja cadastrado como participante da viagem; é uma associação bidirecional mantida durante todo o ciclo de vida da reserva.
- **Agregação** – `Viagem` agrega participantes (`List[Pessoa]`) e reservas, permitindo que pessoas existam independentemente enquanto são agrupadas dentro da viagem para organizar o grupo excursionista.
- **Composição** – `ItinerarioDia` só pode existir vinculado a uma viagem e valida se a data pertence ao intervalo do roteiro; passeios adicionados ao dia são destruídos quando o dia sai do itinerário, caracterizando composição.

### 3.3 Herança e classes abstratas
- `ValidadorAbstrato` concentra rotinas de validação (CPF, celular, cartão e chave Pix) reutilizadas pelas entidades que precisam desses comportamentos.
- `Pagamento` é uma classe abstrata que define a interface `detalhes` e valida regras comuns a qualquer pagamento. As subclasses `PagamentoDinheiro`, `PagamentoPix` e `PagamentoCartao` especializam validações de Pix e cartão e personalizam a descrição do comprovante.

## 4. Critérios de cadastros, registros e relatórios
### 4.1 Cadastros com inclusão, alteração, exclusão e listagem
- **Pessoas** – cadastro completo, incluindo prevenção de duplicidade pelo identificador, atualização segura e listagem formatada.
- **Viagens** – CRUD completo com preservação dos participantes ao alterar e menu para gerenciar a lista de pessoas vinculadas.
- **Transportes** – submenus para empresas, meios e trechos, cada qual com inclusão, alteração, exclusão e listagem; as operações cruzam dependências (trechos dependem de empresa/meio).
- **Itinerário de passeios** – permite registrar dias do roteiro e administrar passeios associados, garantindo que a data esteja dentro da viagem.

### 4.2 Registros operacionais
- **Reservas de hospedagem** – vinculam responsáveis e viagens existentes, controlam conflitos de período e expõem CRUD completo com listagem por viagem.
- **Pagamentos** – registram transações por modalidade (dinheiro, Pix, cartão), calculam saldo por participante e oferecem exclusão/listagem filtradas por viagem.
- **Compras de trechos** – conectam viagens a deslocamentos e permitem consultar as passagens compradas por excursão.

### 4.3 Relatórios/Pesquisas
`ControladorRelatorios` reúne consultas analíticas, como destinos mais populares, viagens mais caras/baratas, passeios recorrentes e somatório de hospedagens por viagem, cumprindo o requisito de geração de relatórios a partir dos registros armazenados.

## 5. Aplicação do padrão MVC
- **Model** – entidades de domínio encapsulam regras e invariantes.
- **View** – classes `Tela*` recebem dados simples e exibem menus; os controladores convertem objetos antes de passá-los para a camada de view.
- **Controller** – orquestram as regras de negócio e navegam entre telas, mantendo o fluxo da aplicação. O `ControladorSistema` instancía todos os controladores e injeta dependências entre eles, reforçando a separação das camadas.

## 6. Tratamento de exceções
Os controladores adotam blocos `try/except` para capturar violações levantadas pelas entidades e apresentar mensagens amigáveis. Exemplos:

- `ControladorPessoa.incluir` e `alterar` tratam erros de validação ao criar pessoas e mensagens de duplicidade.
- `ControladorViagem.incluir`/`alterar` e `gerenciar_participantes` convertem exceções de negócio (datas inválidas, participante duplicado) em feedback para a interface.
- `ControladorReserva` encapsula múltiplas validações (existência de viagem/pessoa, conflitos de período) e garante rollback quando a entidade acusa sobreposição de reserva.
- `ControladorTransporte` e `ControladorPagamento` protegem todas as operações de cadastro com tratamentos específicos, inclusive garantindo que dependências existam antes de concluir a operação.
- O `ControladorSistema` intercepta exceções ao salvar/carregar arquivos, diferenciando erros de E/S e dados inválidos.

## 7. Persistência e recuperação de estado
`DataStore` percorre todos os controladores para montar um dicionário serializável, grava em JSON e depois reconstrói o grafo de objetos utilizando `from_strings`. O processo recria viagens, reassocia participantes, restabelece reservas, pagamentos, trechos, compras e itinerários, garantindo consistência do sistema após reinicialização.

## 8. Fluxo de execução
O método `ControladorSistema.inicia` apresenta o menu principal, delegando para cada controlador e para as operações de salvar/carregar dados. Esse orquestrador centraliza o ciclo de vida da aplicação e permite que cada módulo mantenha suas próprias responsabilidades seguindo o padrão MVC.

## 9. Conclusão
O sistema de viagens cumpre integralmente os critérios avaliativos: possui cadastros e registros completos, gera relatórios úteis, utiliza herança, classes abstratas e relacionamentos estruturados, aplica o padrão MVC e trata exceções em todos os fluxos críticos. A combinação de entidades ricas em regras de negócio com controladores responsáveis garante um design modular, coeso e facilmente extensível.
