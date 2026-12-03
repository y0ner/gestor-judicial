import pytest

from tests.almacen_memoria import AlmacenMemoria
from tests.contrato_almacen import ContratoAlmacen


class TestAlmacenMemoria(ContratoAlmacen):
    @pytest.fixture
    def almacen(self):
        return AlmacenMemoria()
