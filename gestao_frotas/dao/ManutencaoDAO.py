from datetime import date
from decimal import Decimal
from sqlalchemy.orm import joinedload
from models.Conexao import Session
from models.RegistroManutencao import RegistroManutencao


class ManutencaoDAO:
    def inserir(
        self,
        id_veiculo: int,
        data_manutencao: date,
        odometro_km: int,
        tipo_manutencao: str,
        descricao_servico: str,
        custo: Decimal,
    ) -> RegistroManutencao:
        session = Session()
        try:
            registro = RegistroManutencao(
                id_veiculo=id_veiculo,
                data_manutencao=data_manutencao,
                odometro_km=odometro_km,
                tipo_manutencao=tipo_manutencao,
                descricao_servico=descricao_servico.strip(),
                custo=custo,
            )
            session.add(registro)
            session.commit()
            session.refresh(registro)
            return registro
        except Exception as erro:
            session.rollback()
            raise erro
        finally:
            session.close()

    def listar(self, id_veiculo: int = None) -> list[RegistroManutencao]:
        session = Session()
        try:
            query = session.query(RegistroManutencao).options(
                joinedload(RegistroManutencao.veiculo)
            )
            if id_veiculo:
                query = query.filter(RegistroManutencao.id_veiculo == id_veiculo)
            return query.order_by(RegistroManutencao.data_manutencao.desc()).all()
        finally:
            session.close()

    def procurar_por_id(self, manutencao_id: int) -> RegistroManutencao | None:
        session = Session()
        try:
            return (
                session.query(RegistroManutencao)
                .options(joinedload(RegistroManutencao.veiculo))
                .filter(RegistroManutencao.id == manutencao_id)
                .first()
            )
        finally:
            session.close()

    def alterar(
        self,
        manutencao_id: int,
        id_veiculo: int,
        data_manutencao: date,
        odometro_km: int,
        tipo_manutencao: str,
        descricao_servico: str,
        custo: Decimal,
    ) -> bool:
        session = Session()
        try:
            registro = session.get(RegistroManutencao, manutencao_id)
            if not registro:
                return False
            registro.id_veiculo = id_veiculo
            registro.data_manutencao = data_manutencao
            registro.odometro_km = odometro_km
            registro.tipo_manutencao = tipo_manutencao
            registro.descricao_servico = descricao_servico.strip()
            registro.custo = custo
            session.commit()
            return True
        except Exception as erro:
            session.rollback()
            raise erro
        finally:
            session.close()

    def apagar(self, manutencao_id: int) -> int | None:
        session = Session()
        try:
            registro = session.get(RegistroManutencao, manutencao_id)
            if not registro:
                return None
            veiculo_id = registro.id_veiculo
            session.delete(registro)
            session.commit()
            return veiculo_id
        except Exception as erro:
            session.rollback()
            raise erro
        finally:
            session.close()