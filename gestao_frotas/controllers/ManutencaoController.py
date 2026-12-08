from datetime import datetime
from decimal import Decimal
from flask import render_template, request
from flask_login import login_required
from dao.VeiculoDAO import VeiculoDAO
from dao.ManutencaoDAO import ManutencaoDAO
from controllers.VeiculoController import prontuario_veiculo
from main import app

veiculo_dao = VeiculoDAO()
manutencao_dao = ManutencaoDAO()

@app.route("/manutencoes/novo/<int:veiculo_id>", methods=["GET"])
@app.route("/manutencao/cadastro", methods=["GET"])
@login_required
def cadastro_manutencao(veiculo_id=None):
    if veiculo_id is None:
        veiculo_id = request.args.get("veiculo_id", type=int)
    veiculos = veiculo_dao.listar()
    veiculo = veiculo_dao.procurar_por_id(veiculo_id) if veiculo_id else None
    return render_template("manutencoes/cad.html", veiculos=veiculos, veiculo_id=veiculo_id, veiculo=veiculo)

@app.route("/manutencao/salvar", methods=["POST"])
@login_required
def salvar_manutencao():
    id_veiculo = int(request.form.get("id_veiculo"))
    data_manutencao = datetime.strptime(request.form.get("data_manutencao"), "%Y-%m-%d").date()
    odometro_km = int(request.form.get("odometro_km"))
    tipo_manutencao = request.form.get("tipo_manutencao")
    descricao_servico = request.form.get("descricao_servico")
    custo = Decimal(request.form.get("custo").replace(",", "."))

    if request.form.get("id"):
        manutencao_dao.alterar(
            manutencao_id=int(request.form.get("id")),
            id_veiculo=id_veiculo, data_manutencao=data_manutencao,
            odometro_km=odometro_km, tipo_manutencao=tipo_manutencao,
            descricao_servico=descricao_servico, custo=custo
        )
        return prontuario_veiculo(id_veiculo, "Manutenção atualizada com sucesso!")
    else:
        manutencao_dao.inserir(
            id_veiculo=id_veiculo, data_manutencao=data_manutencao,
            odometro_km=odometro_km, tipo_manutencao=tipo_manutencao,
            descricao_servico=descricao_servico, custo=custo
        )
        return prontuario_veiculo(id_veiculo, "Serviço de manutenção registrado com sucesso!")

@app.route("/manutencoes/editar/<int:id>")
@app.route("/manutencao/editar/<int:id>")
@login_required
def pre_editar_manutencao(id):
    registro = manutencao_dao.procurar_por_id(id)
    veiculos = veiculo_dao.listar()
    if registro:
        veiculo = veiculo_dao.procurar_por_id(registro.id_veiculo)
        return render_template(
            "manutencoes/cad.html",
            obg=registro,
            manutencao=registro,
            veiculos=veiculos,
            veiculo_id=registro.id_veiculo,
            veiculo=veiculo
        )
    return prontuario_veiculo(1, "Registro de manutenção não encontrado.")

@app.route("/manutencoes/deletar/<int:id>", methods=["GET", "POST"])
@app.route("/manutencoes/excluir/<int:id>", methods=["GET", "POST"])
@app.route("/manutencao/deletar/<int:id>", methods=["GET", "POST"])
@login_required
def deletar_manutencao(id):
    veiculo_id = manutencao_dao.apagar(id)
    if veiculo_id:
        return prontuario_veiculo(veiculo_id, "Registro de manutenção excluído com sucesso!")
    return prontuario_veiculo(1, "Registro não encontrado.")