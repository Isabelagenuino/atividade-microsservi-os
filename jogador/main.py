from fastapi import FastAPI, HTTPException
import time

app = FastAPI(title="Serviço de Jogador")

bd_jogadores = {
    1: {"id": 1, "nome_usuario": "DevNinja", "nivel": "Ouro", "xp_total": 4500},
    2: {"id": 2, "nome_usuario": "PythonMaster", "nivel": "Platina", "xp_total": 8200}
}

@app.get("/jogadores/{id}")
def obter_jogador(id: int, atraso: int = 0):
    """
    Retorna os dados do jogador. 
    O parâmetro 'atraso' simula lentidão na resposta.
    """
    if atraso > 0:
        time.sleep(atraso) 
        
    if id not in bd_jogadores:
        raise HTTPException(status_code=404, detail="Jogador não encontrado")
        
    return bd_jogadores[id]