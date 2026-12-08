from datetime import date
from sqlalchemy.orm import joinedload
from models.Conexao import Session
from models.Veiculo import Veiculo


class VeiculoDAO:
    def inserir(
        self,
        placa: str,
        marca: str,
        modelo: str,
        ano_fabricacao: int,
        chassi: str,
        data_aquisicao: date,
        status: str = "Ativo",
    ) -> Veiculo:
        session = Session()
        try:
            veiculo = Veiculo(
                placa=placa.strip().upper(),
                marca=marca.strip(),
                modelo=modelo.strip(),
                ano_fabricacao=ano_fabricacao,
                chassi=chassi.strip().upper(),
                data_aquisicao=data_aquisicao,
                status=status,
            )
            session.add(veiculo)
            session.commit()
            session.refresh(veiculo)
            return veiculo
        except Exception as erro:
            session.rollback()
            raise erro
        finally:
            session.close()

    def listar(
        self, placa: str = "", status: str = "", marca: str = "", modelo: str = ""
    ) -> list[Veiculo]:
        session = Session()
        try:
            query = session.query(Veiculo).options(joinedload(Veiculo.manutencoes))
            if placa:
                query = query.filter(Veiculo.placa.ilike(f"%{placa.strip()}%"))
            if status:
                query = query.filter(Veiculo.status == status.strip())
            if marca:
                query = query.filter(Veiculo.marca.ilike(f"%{marca.strip()}%"))
            if modelo:
                query = query.filter(Veiculo.modelo.ilike(f"%{modelo.strip()}%"))
            return query.order_by(Veiculo.id.desc()).all()
        finally:
            session.close()

    def procurar_por_id(self, veiculo_id: int) -> Veiculo | None:
        session = Session()
        try:
            return (
                session.query(Veiculo)
                .options(joinedload(Veiculo.manutencoes))
                .filter(Veiculo.id == veiculo_id)
                .first()
            )
        finally:
            session.close()

    def alterar(
        self,
        veiculo_id: int,
        placa: str,
        marca: str,
        modelo: str,
        ano_fabricacao: int,
        chassi: str,
        data_aquisicao: date,
        status: str,
    ) -> bool:
        session = Session()
        try:
            veiculo = session.get(Veiculo, veiculo_id)
            if not veiculo:
                return False
            veiculo.placa = placa.strip().upper()
            veiculo.marca = marca.strip()
            veiculo.modelo = modelo.strip()
            veiculo.ano_fabricacao = ano_fabricacao
            veiculo.chassi = chassi.strip().upper()
            veiculo.data_aquisicao = data_aquisicao
            veiculo.status = status
            session.commit()
            return True
        except Exception as erro:
            session.rollback()
            raise erro
        finally:
            session.close()

    def apagar(self, veiculo_id: int) -> tuple[bool, str]:
        session = Session()
        try:
            veiculo = session.get(Veiculo, veiculo_id)
            if not veiculo:
                return False, "Veículo não encontrado."
            if len(veiculo.manutencoes) > 0:
                veiculo.status = "Inativo"
                session.commit()
                return (
                    True,
                    "Veículo possui histórico de manutenção: status alterado para Inativo.",
                )
            session.delete(veiculo)
            session.commit()
            return True, "Veículo removido com sucesso."
        except Exception as erro:
            session.rollback()
            raise erro
        finally:
            session.close()