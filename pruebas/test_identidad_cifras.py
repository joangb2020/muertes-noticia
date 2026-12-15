"""Cada macro de la referencia congelada sale igual en cifras/cifras.tex y cada canónica conserva su valor."""

import comparar_cifras


def test_identidad_cifras():
    """Cero diferencias entre el registro y la referencia del punto cero (salvo las dos claves renombradas)."""
    resultado = comparar_cifras.comparar()
    assert resultado["macros"] == 1362
    assert resultado["canonicas"] == 462
    assert resultado["diferencias"] == [], resultado["diferencias"][:10]
