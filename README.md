# IFSP-PTB - PTBDAMS: APIs REST - Atividade de Microsserviços

**Aluna:** Isabela Genuino de Oliveira
**Professor:** Luiz Albano

Esta atividade exemplifica a implementação de dois microsserviços demonstrando a comunicação direta (síncrona) entre eles. É parte da aula da disciplina "Desenvolvimento de APIs e Microsserviços" do curso TADS - Campus Pirituba.

## Cenário proposto:
Para aplicar os conceitos além do exemplo clássico de e-commerce, foi criado um cenário de um **Aplicativo de Perguntas Gamificado (Q&A)**.

* **Microsserviço 1 – Jogador**
  * Endpoint: `/jogadores/{id}`
  * Retorna dados mockados do perfil e nível do jogador.
* **Microsserviço 2 – Partida**
  * Endpoint: `/partidas/{id}`
  * Deve consultar os dados do jogador de forma síncrona para montar o resumo da partida.

## Tecnologias utilizadas:
* FastAPI (Python)
* REST API (Comunicação HTTP)
* Docker & Docker Compose

---

## Subindo e Testando a Aplicação

### 1. Subindo os containers
No terminal, na raiz do projeto, execute o comando:
```bash
docker-compose up --build

Comportamento da Infraestrutura:

O Docker constrói as imagens isoladas para jogador e partida.

Os containers sobem em uma rede interna compartilhada (ms-network).

O Serviço de Jogador é exposto na porta 8000 e o Serviço de Partida na porta 8001.

A comunicação interna ocorre pelo nome do container. O Serviço de Partida consome a URL: http://jogador:8000/jogadores/{id}.

Relato de Simulações e Tratamento de Erros
Abaixo estão documentados os testes realizados e os comportamentos programados na arquitetura para lidar com o acoplamento síncrono.

1. Funcionamento Integrado (Cenário Ideal)
Ação: Requisição GET http://localhost:8001/partidas/1001.

Comportamento: O Serviço de Partida recebe a requisição, identifica o id_jogador associado à partida e faz uma chamada HTTP síncrona para o Serviço de Jogador.

Resultado: Os dados são mesclados com sucesso, retornando o seguinte JSON:

JSON
{
  "id_partida": 1001,
  "categoria_quiz": "Programação Web",
  "pontuacao_obtida": 95,
  "info_jogador": {
    "id": 1,
    "nome_usuario": "DevNinja",
    "nivel": "Ouro",
    "xp_total": 4500
  }
}
2. Simulação de Falha de Comunicação (Serviço Offline)
Ação: O container do Serviço de Jogador foi interrompido e uma nova requisição foi feita ao Serviço de Partida.

Comportamento: A requisição requests.get falha imediatamente por recusa de conexão.

Tratamento: O bloco try/except no código da Partida captura a exceção requests.exceptions.ConnectionError e impede que a aplicação quebre, retornando um erro HTTP 503 (Service Unavailable) com a mensagem customizada: "Serviço Indisponível: O Serviço de Jogador está offline."

3. Simulação de Latência e Timeout
Ação: Foi injetado um atraso no Serviço de Jogador passando o parâmetro ?simular_atraso=5 na requisição para a Partida, forçando o microsserviço base a aguardar 5 segundos antes de responder.

Comportamento: O Serviço de Partida foi configurado com um timeout=3 (tempo limite de 3 segundos) na sua requisição HTTP.

Tratamento: Ao atingir 3 segundos de espera sem resposta, o Serviço de Partida aborta a operação, captura a exceção requests.exceptions.Timeout e retorna um erro HTTP 504 (Gateway Timeout) com a mensagem: "Tempo Limite Excedido: O Serviço de Jogador demorou muito para responder."

Análise Teórica
Neste tipo de implementação (Comunicação Síncrona via HTTP), quais problemas podem ocorrer?

A comunicação síncrona gera um forte acoplamento entre os microsserviços. Os três principais problemas que ocorrem são:

Forte Acoplamento e Ponto Único de Falha: O Serviço de Partida depende integralmente da disponibilidade do Serviço de Jogador. Se o serviço base falha, a funcionalidade da partida é comprometida, gerando uma falha em cascata no sistema.

Amplificação de Latência: O tempo de resposta para o cliente final é cumulativo. Ele soma o tempo de processamento da Partida, o tempo de tráfego na rede interna e o tempo de processamento do Jogador. Um gargalo no serviço base deixa toda a cadeia lenta.

Exaustão de Recursos (Thread Blocking): Durante a espera pela resposta HTTP, a thread do Serviço de Partida fica bloqueada de forma ociosa. Em um cenário de alto tráfego com o Serviço de Jogador apresentando lentidão, o Serviço de Partida pode esgotar seu pool de conexões e memória rapidamente, derrubando a aplicação por exaustão de recursos.

