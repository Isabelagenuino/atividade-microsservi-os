from fastapi import FastAPI, HTTPException
import requests

app = FastAPI(title="Serviço de Partida")

bd_partidas = {
    1001: {"id": 1001, "categoria": "Programação Web", "pontuacao": 95, "id_jogador": 1},
    1002: {"id": 1002, "categoria": "Banco de Dados", "pontuacao": 80, "id_jogador": 2}
}

URL_SERVICO_JOGADOR = "http://jogador:8000/jogadores"

@app.get("/partidas/{id}")
def obter_partida(id: int, simular_atraso: int = 0):
    if id not in bd_partidas:
        raise HTTPException(status_code=404, detail="Partida não encontrada")

    partida = bd_partidas[id]
    id_jogador = partida["id_jogador"]

    try:
        resposta = requests.get(
            f"{URL_SERVICO_JOGADOR}/{id_jogador}?atraso={simular_atraso}", 
            timeout=3
        )
        resposta.raise_for_status()
        dados_jogador = resposta.json()
        
    except requests.exceptions.Timeout:
        raise HTTPException(status_code=504, detail="Tempo Limite Excedido: O Serviço de Jogador demorou muito para responder.")
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail="Serviço Indisponível: O Serviço de Jogador está offline.")
    except requests.exceptions.HTTPError as e:
        raise HTTPException(status_code=resposta.status_code, detail=f"Erro no Serviço de Jogador: {str(e)}")

    return {
        "id_partida": partida["id"],
        "categoria_quiz": partida["categoria"],
        "pontuacao_obtida": partida["pontuacao"],
        "info_jogador": dados_jogador
    }