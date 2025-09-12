from flask import Flask, Response, request
from flask_sqlalchemy import SQLAlchemy
import json

app = Flask('vet')

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:Senai%40134@127.0.0.1/clinica'

mydb = SQLAlchemy(app)

# ------------------------
# MODELO CLIENTE
# ------------------------

class Cliente(mydb.Model):
    __tablename__ = 'cliente'
    id_cliente = mydb.Column(mydb.Integer, primary_key=True)
    nome = mydb.Column(mydb.String(255))
    endereco = mydb.Column(mydb.String(255))
    telefone = mydb.Column(mydb.String(255))

    def to_json(self):
        return {
            'id_cliente': self.id_cliente,
            'nome': self.nome,
            'endereco': self.endereco,
            'telefone': self.telefone,
        }

# ------------------------
# FUNÇÃO AUXILIAR
# ------------------------

def gera_resposta(status, conteudo, mensagem=False):
    body = {}
    body['dados'] = conteudo 
    if mensagem:
        body['mensagem'] = mensagem
    return Response(json.dumps(body), status=status, mimetype='application/json')

# ------------------------
# ROTAS CLIENTE (CRUD)
# ------------------------

# CREATE
@app.route('/cliente', methods=['POST'])
def criar_cliente():
    requisicao = request.get_json()
    try:
        cliente = Cliente(
            nome=requisicao['nome'],
            endereco=requisicao['endereco'],
            telefone=requisicao['telefone']
        )
        mydb.session.add(cliente)
        mydb.session.commit()
        return gera_resposta(201, cliente.to_json(), 'Cliente criado com sucesso')
    except Exception as e:
        print('Erro:', e)
        return gera_resposta(400, {}, "Erro ao cadastrar cliente")

# READ ALL
@app.route('/cliente', methods=['GET'])
def listar_clientes():
    clientes = Cliente.query.all()
    clientes_json = [cliente.to_json() for cliente in clientes]
    return gera_resposta(200, clientes_json, "Lista de clientes")

# READ ONE
@app.route('/cliente/<id_cliente_pam>', methods=['GET'])
def selecionar_cliente_id(id_cliente_pam):
    cliente = Cliente.query.filter_by(id_cliente=id_cliente_pam).first()
    if not cliente:
        return gera_resposta(404, {}, "Cliente não encontrado")
    return gera_resposta(200, cliente.to_json(), "Cliente encontrado")

# UPDATE
@app.route('/cliente/<id_cliente_pam>', methods=['PUT'])
def atualizar_cliente(id_cliente_pam):
    cliente = Cliente.query.filter_by(id_cliente=id_cliente_pam).first()
    if not cliente:
        return gera_resposta(404, {}, "Cliente não encontrado")

    requisicao = request.get_json()
    try:
        if 'nome' in requisicao:
            cliente.nome = requisicao['nome']
        if 'endereco' in requisicao:
            cliente.endereco = requisicao['endereco']
        if 'telefone' in requisicao:
            cliente.telefone = requisicao['telefone']

        mydb.session.add(cliente)
        mydb.session.commit()
        return gera_resposta(200, cliente.to_json(), 'Cliente atualizado com sucesso')
    except Exception as e:
        print('Erro:', e)
        return gera_resposta(400, {}, "Erro ao atualizar cliente")

# DELETE
@app.route('/cliente/<id_cliente_pam>', methods=['DELETE'])
def deletar_cliente(id_cliente_pam):
    cliente = Cliente.query.filter_by(id_cliente=id_cliente_pam).first()
    if not cliente:
        return gera_resposta(404, {}, "Cliente não encontrado")

    try:
        mydb.session.delete(cliente)
        mydb.session.commit()
        return gera_resposta(200, cliente.to_json(), 'Cliente deletado com sucesso')
    except Exception as e:
        print('Erro:', e)
        return gera_resposta(400, {}, "Erro ao deletar cliente")

# ------------------------
# MAIN
# ------------------------

if __name__ == '__main__':
    app.run(port=5000, host='localhost', debug=True)
