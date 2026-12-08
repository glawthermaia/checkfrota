from flask import render_template, request
from flask_login import login_required
from dao.AdministradorDAO import AdministradorDAO
from main import app

admin_dao = AdministradorDAO()

@app.route("/usuario/cadastro", methods=["GET", "POST"])
def cadastro_usuario():
    return render_template("/usuarios/cad.html")

@app.route("/usuario/salvar", methods=["POST"])
def salvar_usuario():
    if request.form.get("id"):
        admin_dao.alterar(
            admin_id=int(request.form.get("id")),
            nome=request.form.get("nome"),
            usuario=request.form.get("usuario")
        )
        return lista_usuarios("Usuário editado com sucesso!")
    else:
        admin_dao.inserir(
            nome=request.form.get("nome"),
            usuario=request.form.get("usuario"),
            senha=request.form.get("senha")
        )
        return render_template("login.html", msg="Usuário cadastrado! Faça login para continuar.")

@app.route("/usuario/deletar/<int:id>")
@login_required
def deletar_usuario(id):
    if admin_dao.apagar(id):
        return lista_usuarios("Usuário apagado com sucesso!")
    return lista_usuarios("Usuário não existe!")

@app.route("/usuario/editar/<int:id>")
@login_required
def pre_editar_usuario(id):
    user = admin_dao.procurar_por_id(id)
    if user:
        return render_template("/usuarios/cad.html", usuario=user)
    return lista_usuarios("Usuário não existe!")

@app.route("/usuarios")
@login_required
def lista_usuarios(msg=None):
    usuarios = admin_dao.listar()
    return render_template("usuarios/list.html", usuarios=usuarios, msg=msg)