from flask import Flask, render_template, request, redirect, url_for
from flasgger import Swagger
from flask_login import LoginManager, login_required, login_user, logout_user
from models import Usuario, Veiculo, RegistroManutencao
from models.Conexao import engine, Base
from dao.AdministradorDAO import AdministradorDAO

app = Flask(__name__)
app.config["SECRET_KEY"] = "CHECKFROTA_IFCE_SOBRAL"
app.config["SWAGGER"] = {"produce_examples": True}

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

admin_dao = AdministradorDAO()

@login_manager.user_loader
def load_user(user_id):
    return admin_dao.procurar_por_id(int(user_id))

@app.route("/")
def index():
    return render_template("login.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("usuario") or request.form.get("email") or ""
        password = request.form.get("senha") or ""

        user = admin_dao.autenticar(username, password)
        if user:
            login_user(user)
            return redirect(url_for("lista_veiculos"))
        return render_template("login.html", error="Usuário ou senha inválidos.")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    return redirect(url_for("lista_veiculos"))

from controllers.UsuarioController import *
from controllers.VeiculoController import *
from controllers.VeiculoControllerRest import *
from controllers.ManutencaoController import *
from controllers.ManutencaoControllerRest import *

if "api_listar_veiculos" not in app.view_functions:
    init_veiculo_rest_routes(app)
    init_manutencao_rest_routes(app)

if "flasgger" not in app.blueprints:
    swagger = Swagger(app)

def criar_admin_padrao():
    if not admin_dao.listar():
        admin_dao.inserir("Administrador Frota", "admin@checkfrota.com", "123456")

if __name__ == "__main__":
    Base.metadata.create_all(engine)
    criar_admin_padrao()
    app.run(debug=True, port=5001)