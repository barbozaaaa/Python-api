#importação do Flask
from flask import Flask, request, make_response, jsonify

#importação base de dados
from bd import Carros 

app = Flask('carros')

@app.route('/carrinho', methods=['GET'])
def get_carros():
    return Carros

@app.route('/carrinho/<int:id_pam>', methods = ['GET'])
def get_carros_id(id_pam):
    for car in Carros:
        if car.get('id') == id_pam:
            return jsonify(car)
        
# criar novos registros (post)
@app.route('/carrinho/<int:id_pam>', methods = ['POST'])
def criar_carro():
    car = request.json 
    Carros.append(car)
    return make_response(
        jsonify(
            mensagem = 'Carro cadastrado com sucesso',
            carrinho = car
        ))
    
# deletar novos registros (post)
@app.route('/carrinho/<int:id>', methods = ['DELETE'])
def excluir_carro(id):
    for indice, carro in enumerate(Carros):
        if carro.get('id') == id:
            del Carros[indice]
            return jsonify(
                {'mensagem':'Carro excluido!'}
            )



# Editar novos registros (post)

@app.route('/carrinho/<int:id>', methods = ['PUT'])
def editar_carro(id):
    carro_alterado = request.get_json()
    for indice, carro in enumerate(Carros):
        if carro.get('id') == id:
            Carros[indice].update(carro_alterado)
            return jsonify(
                Carros[indice]
                )

       

        










app.run(port=5000, host='localhost', debug=True)