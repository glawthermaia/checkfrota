from werkzeug.security import generate_password_hash, check_password_hash
from models.Conexao import Session
from models.Usuario import Usuario

class AdministradorDAO:
    def inserir(self, nome: str, usuario: str, senha: str) -> Usuario:
        session = Session()
        try:
            admin = Usuario(
                id=None,
                nome=nome.strip(),
                usuario=usuario.strip(),
                senha=generate_password_hash(senha)
            )
            session.add(admin)
            session.commit()
            session.refresh(admin)
            return admin
        except Exception as erro:
            session.rollback()
            raise erro
        finally:
            session.close()

    def listar(self) -> list[Usuario]:
        session = Session()
        try:
            return session.query(Usuario).order_by(Usuario.nome).all()
        finally:
            session.close()

    def procurar_por_id(self, admin_id: int) -> Usuario | None:
        session = Session()
        try:
            return session.get(Usuario, admin_id)
        finally:
            session.close()

    def alterar(self, admin_id: int, nome: str, usuario: str, nova_senha: str = None) -> bool:
        session = Session()
        try:
            admin = session.get(Usuario, admin_id)
            if not admin:
                return False
            admin.nome = nome.strip()
            admin.usuario = usuario.strip()
            if nova_senha:
                admin.senha = generate_password_hash(nova_senha)
            session.commit()
            return True
        except Exception as erro:
            session.rollback()
            raise erro
        finally:
            session.close()

    def apagar(self, admin_id: int) -> bool:
        session = Session()
        try:
            admin = session.get(Usuario, admin_id)
            if not admin:
                return False
            session.delete(admin)
            session.commit()
            return True
        except Exception as erro:
            session.rollback()
            raise erro
        finally:
            session.close()

    def autenticar(self, nome_usuario: str, senha: str) -> Usuario | None:
        if not nome_usuario or not senha:
            return None
        session = Session()
        try:
            admin = session.query(Usuario).filter_by(usuario=nome_usuario.strip()).first()
            if admin and check_password_hash(admin.senha, senha):
                return admin
            return None
        finally:
            session.close()