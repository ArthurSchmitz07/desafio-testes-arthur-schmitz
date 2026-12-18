"""Dados, operações e verificações compartilhados pelos testes de API."""

import pytest

pytest.register_assert_rewrite("tests.helpers.asserts", "tests.helpers.viagens")
