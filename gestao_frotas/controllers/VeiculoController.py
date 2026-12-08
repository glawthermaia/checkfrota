from datetime import datetime
from flask import render_template, request
from flask_login import login_required
from sqlalchemy.exc import IntegrityError
from dao.VeiculoDAO import VeiculoDAO
from main import app

veiculo_dao = VeiculoDAO()

@app.route("/veiculos/novo", methods=["GET", "POST"])
@app.route("/veiculo/cadastro", methods=["GET", "POST"])
@login_required
def cadastro_veiculo():
    return render_template("veiculos/cad.html")

@app.route("/veiculo/salvar", methods=["POST"])
@login_required
def salvar_veiculo():
    placa = request.form.get("placa", "")
    chassi = request.form.get("chassi", "")
    marca = request.form.get("marca", "")
    modelo = request.form.get("modelo", "")
    ano_fabricacao = int(request.form.get("ano_fabricacao"))
    data_aquisicao = datetime.strptime(request.form.get("data_aquisicao"), "%Y-%m-%d").date()
    status = request.form.get("status", "Ativo")

    try:
        if request.form.get("id"):
            veiculo_dao.alterar(
                veiculo_id=int(request.form.get("id")),
                placa=placa, marca=marca, modelo=modelo,
                ano_fabricacao=ano_fabricacao, chassi=chassi,
                data_aquisicao=data_aquisicao, status=status
            )
            return lista_veiculos("Veículo atualizado com sucesso!")
        else:
            veiculo_dao.inserir(
                placa=placa, marca=marca, modelo=modelo,
                ano_fabricacao=ano_fabricacao, chassi=chassi,
                data_aquisicao=data_aquisicao, status=status
            )
            return lista_veiculos("Veículo cadastrado com sucesso!")
    except IntegrityError:
        return lista_veiculos("Erro: Placa ou Chassi já cadastrado no sistema.")

@app.route("/veiculo/editar/<int:id>")
@login_required
def pre_editar_veiculo(id):
    veiculo = veiculo_dao.procurar_por_id(id)
    if veiculo:
        return render_template("veiculos/cad.html", veiculo=veiculo)
    return lista_veiculos("Veículo não encontrado!")

@app.route("/veiculo/status/<int:id>", methods=["GET", "POST"])
@app.route("/veiculo/desativar/<int:id>", methods=["GET", "POST"])
@login_required
def desativar_veiculo(id):
    novo_status = request.values.get("status", "").strip()
    if novo_status:
        _, mensagem = veiculo_dao.atualizar_status(id, novo_status)
    else:
        _, mensagem = veiculo_dao.apagar(id)
    return lista_veiculos(mensagem)

@app.route("/veiculo/detalhar/<int:id>")
@app.route("/veiculo/prontuario/<int:id>")
@login_required
def detalhar_veiculo(id, msg=None):
    veiculo = veiculo_dao.procurar_por_id(id)
    if not veiculo:
        return lista_veiculos("Veículo não encontrado!")
    return render_template(
        "veiculos/detalhe.html",
        veiculo=veiculo,
        custo_total=veiculo.custo_total_manutencao,
        msg=msg
    )

def prontuario_veiculo(id, msg=None):
    return detalhar_veiculo(id, msg)

@app.route("/veiculo/buscar", methods=["GET", "POST"])
@login_required
def buscar_veiculo():
    return lista_veiculos()

@app.route("/veiculos", methods=["GET", "POST"])
@login_required
def lista_veiculos(msg=None):
    termo = (
        request.values.get("termo")
        or request.values.get("busca")
        or request.values.get("q")
        or request.values.get("consulta")
        or request.values.get("placa_id")
        or ""
    ).strip()

    filtro_placa = (request.values.get("placa") or termo).strip()
    filtro_status = request.values.get("status", "").strip()
    filtro_marca = request.values.get("marca", "").strip()
    filtro_modelo = request.values.get("modelo", "").strip()

    todos = veiculo_dao.listar()

    if filtro_placa.isdigit():
        encontrado = veiculo_dao.procurar_por_id(int(filtro_placa))
        veiculos = [encontrado] if encontrado else []
    else:
        veiculos = veiculo_dao.listar(filtro_placa, filtro_status, filtro_marca, filtro_modelo)

    kpis = {
        "total": len(todos),
        "ativos": sum(1 for v in todos if v.status == "Ativo"),
        "manutencao": sum(1 for v in todos if v.status == "Em Manutenção"),
        "inativos": sum(1 for v in todos if v.status == "Inativo"),
        "vendidos": sum(1 for v in todos if v.status == "Vendido"),
        "custo_geral": sum(v.custo_total_manutencao for v in todos)
    }

    return render_template(
        "veiculos/list.html",
        veiculos=veiculos,
        kpis=kpis,
        filtros={
            "termo": termo,
            "placa": filtro_placa,
            "status": filtro_status,
            "marca": filtro_marca,
            "modelo": filtro_modelo
        },
        msg=msg
    )