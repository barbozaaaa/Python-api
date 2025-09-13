from flask import Flask, Response, request
from flask_sqlalchemy import SQLAlchemy
import json
from datetime import datetime

app = Flask('vet')

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:Senai%40134@127.0.0.1/clinica'

mydb = SQLAlchemy(app)

# -----------------------------
# MODELOS
# -----------------------------

class Cliente(mydb.Model):
    __tablename__ = 'cliente'  # deve bater com o nome exato da tabela no banco
    id_cliente = mydb.Column(mydb.Integer, primary_key=True)
    nome = mydb.Column(mydb.String(255))
    endereco = mydb.Column(mydb.String(255))
    telefone = mydb.Column(mydb.String(255))

    def to_json(self):
        return {
            'id_cliente': self.id_cliente,
            'nome': self.nome,
            'endereco': self.endereco,
            'telefone': self.telefone
        }


class Pet(mydb.Model):
    __tablename__ = 'pets'
    id_pet = mydb.Column(mydb.Integer, primary_key=True)
    nome = mydb.Column(mydb.String(255))
    tipo = mydb.Column(mydb.String(255))
    raca = mydb.Column(mydb.String(255))
    data_nasc = mydb.Column(mydb.Date)
    idade = mydb.Column(mydb.String(255))
    id_cliente = mydb.Column(mydb.Integer, mydb.ForeignKey('cliente.id_cliente'), nullable=False)

    cliente = mydb.relationship('Cliente', backref='pets')  # relacionamento

    def to_json(self):
        return {
            'id_pet': self.id_pet,
            'nome': self.nome,
            'tipo': self.tipo,
            'raca': self.raca,
            'data_nasc': self.data_nasc.strftime('%Y-%m-%d') if self.data_nasc else None,
            'idade': self.idade,
            'id_cliente': self.id_cliente
        }

# -----------------------------
# FUNÇÃO AUXILIAR DE RESPOSTA
# -----------------------------

def gera_resposta(status, conteudo, mensagem=False):
    body = {}
    body['dados'] = conteudo
    if mensagem:
        body['mensagem'] = mensagem
    return Response(json.dumps(body, ensure_ascii=False), status=status, mimetype='application/json')

# -----------------------------
# ROTAS PETS (CRUD COMPLETO)
# -----------------------------

# LISTAR TODOS OS PETS
@app.route('/pets', methods=['GET'])
def listar_pets():
    pets = Pet.query.all()
    pets_json = [pet.to_json() for pet in pets]
    return gera_resposta(200, pets_json, "Lista de pets")

# BUSCAR PET POR ID
@app.route('/pets/<int:id_pet>', methods=['GET'])
def selecionar_pet_id(id_pet):
    pet = Pet.query.get(id_pet)
    if not pet:
        return gera_resposta(404, {}, "Pet não encontrado")
    return gera_resposta(200, pet.to_json(), "Pet encontrado")

# CRIAR PET
@app.route('/pets', methods=['POST'])
def criar_pet():
    if not request.is_json:
        return gera_resposta(415, {}, "Content-Type deve ser application/json")

    requisicao = request.get_json()
    if not requisicao:
        return gera_resposta(400, {}, "Requisição inválida: JSON não enviado")

    campos_obrigatorios = ['nome', 'tipo', 'raca', 'data_nasc', 'id_cliente', 'idade']
    for campo in campos_obrigatorios:
        if campo not in requisicao:
            return gera_resposta(400, {}, f"Campo '{campo}' é obrigatório")

    # valida cliente
    cliente = Cliente.query.get(requisicao['id_cliente'])
    if not cliente:
        return gera_resposta(400, {}, "id_cliente informado não existe")

    # converte data
    try:
        data_nasc = datetime.strptime(requisicao['data_nasc'], '%Y-%m-%d').date()
    except ValueError:
        return gera_resposta(400, {}, "data_nasc deve estar no formato YYYY-MM-DD")

    try:
        pet = Pet(
            nome=requisicao['nome'],
            tipo=requisicao['tipo'],
            raca=requisicao['raca'],
            data_nasc=data_nasc,
            idade=requisicao['idade'],
            id_cliente=requisicao['id_cliente']
        )
        mydb.session.add(pet)
        mydb.session.commit()
        return gera_resposta(201, pet.to_json(), 'Pet criado com sucesso')
    except Exception as e:
        mydb.session.rollback()
        print('Erro ao criar pet:', e)
        return gera_resposta(500, {}, "Erro interno ao cadastrar pet")

# ATUALIZAR PET
@app.route('/pets/<int:id_pet>', methods=['PUT'])
def atualizar_pet(id_pet):
    pet = Pet.query.get(id_pet)
    if not pet:
        return gera_resposta(404, {}, "Pet não encontrado")

    if not request.is_json:
        return gera_resposta(415, {}, "Content-Type deve ser application/json")

    requisicao = request.get_json()

    try:
        if 'nome' in requisicao:
            pet.nome = requisicao['nome']
        if 'tipo' in requisicao:
            pet.tipo = requisicao['tipo']
        if 'raca' in requisicao:
            pet.raca = requisicao['raca']
        if 'data_nasc' in requisicao:
            try:
                pet.data_nasc = datetime.strptime(requisicao['data_nasc'], '%Y-%m-%d').date()
            except ValueError:
                return gera_resposta(400, {}, "data_nasc deve estar no formato YYYY-MM-DD")
        if 'idade' in requisicao:
            pet.idade = requisicao['idade']
        if 'id_cliente' in requisicao:
            cliente = Cliente.query.get(requisicao['id_cliente'])
            if not cliente:
                return gera_resposta(400, {}, "id_cliente informado não existe")
            pet.id_cliente = requisicao['id_cliente']

        mydb.session.add(pet)
        mydb.session.commit()
        return gera_resposta(200, pet.to_json(), "Pet atualizado com sucesso")
    except Exception as e:
        mydb.session.rollback()
        print('Erro ao atualizar pet:', e)
        return gera_resposta(500, {}, "Erro interno ao atualizar pet")

# DELETAR PET
@app.route('/pets/<int:id_pet>', methods=['DELETE'])
def deletar_pet(id_pet):
    pet = Pet.query.get(id_pet)
    if not pet:
        return gera_resposta(404, {}, "Pet não encontrado")

    try:
        mydb.session.delete(pet)
        mydb.session.commit()
        return gera_resposta(200, pet.to_json(), "Pet deletado com sucesso")
    except Exception as e:
        mydb.session.rollback()
        print('Erro ao deletar pet:', e)
        return gera_resposta(500, {}, "Erro interno ao deletar pet")

# -----------------------------
# RODAR APLICACAO
# -----------------------------
if __name__ == '__main__':
    app.run(port=5000, host='localhost', debug=True)
