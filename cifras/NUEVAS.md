# Macros nuevas y macros sin guion

Generado por `cifras/escribir_cifras.py`. No editar a mano: las notas viven en ese guion.

## Notas

- **Juguete (C1).** La enumeración da 188 matrices, 24 llegan al NODF máximo y el p exacto es 0,128, como se esperaba.
  El NODF sale 60,19 (media nula 55,38), no 47,79 (media 43,98): con la convención del repositorio (la de `c04_nodf`)
  la víctima de grado 0 se quita antes de contar. Si se la deja, los pares de víctimas pasan de 21 a 28 y el NODF
  total da 1 625 / 34 = 47,79, que es el valor anterior. Manda el del guion.
- **Escalera (C2).** En el peldaño 2 (grados de víctima fijos, medios al azar) la homofilia por hecho queda dentro de
  la banda del nulo (z = 0,8); en los peldaños 0, 1 y 3 queda fuera. La región y la cercanía quedan fuera en todos.
  El peldaño «hecho como nodo» se calcula solo para los dos NODF y su observado es el de la red por hecho.
- **Tabla por año (C3).** El nulo por año (2 000 redes de lazos por año) terminó en unos 10 s por año: la Tabla 2
  lleva el nulo en las tres columnas.
- **Cota con la máscara de la red (C6).** Con la máscara de la red siguen 64 víctimas sin nota y la cota inferior
  sigue en 28; cambian las celdas sin observar (288) y las aristas (1 042).
- **Sin guion (cuatro macros de `cifras_documento.py`).** `nNotasUno` (1 195; la tabla del flujo da 1 196 notas con
  código final 1), `pdetDifIC`, `pdetOR` y `pdetORIC` (su tabla vive fuera del repositorio). Se copian de la
  referencia congelada y su origen lo dice.

## Macros nuevas

| Clave | Texto | Guion | Qué es |
|---|---|---|---|
| `perfilCaribeN` | `55` | `analisis/a09_cifras/cifras_perfil.py` | víctimas del núcleo: Caribe |
| `perfilCaribeSin` | `5` | `analisis/a09_cifras/cifras_perfil.py` | sin nota localizada: Caribe |
| `perfilCaribePct` | `9{,}1` | `analisis/a09_cifras/cifras_perfil.py` | porcentaje sin nota localizada: Caribe |
| `perfilSuroccidenteN` | `131` | `analisis/a09_cifras/cifras_perfil.py` | víctimas del núcleo: Suroccidente |
| `perfilSuroccidenteSin` | `17` | `analisis/a09_cifras/cifras_perfil.py` | sin nota localizada: Suroccidente |
| `perfilSuroccidentePct` | `13{,}0` | `analisis/a09_cifras/cifras_perfil.py` | porcentaje sin nota localizada: Suroccidente |
| `perfilAntioquiaChocoN` | `73` | `analisis/a09_cifras/cifras_perfil.py` | víctimas del núcleo: Antioquia y Chocó |
| `perfilAntioquiaChocoSin` | `10` | `analisis/a09_cifras/cifras_perfil.py` | sin nota localizada: Antioquia y Chocó |
| `perfilAntioquiaChocoPct` | `13{,}7` | `analisis/a09_cifras/cifras_perfil.py` | porcentaje sin nota localizada: Antioquia y Chocó |
| `perfilCentroSurOrienteN` | `99` | `analisis/a09_cifras/cifras_perfil.py` | víctimas del núcleo: Centro, sur y oriente |
| `perfilCentroSurOrienteSin` | `19` | `analisis/a09_cifras/cifras_perfil.py` | sin nota localizada: Centro, sur y oriente |
| `perfilCentroSurOrientePct` | `19{,}2` | `analisis/a09_cifras/cifras_perfil.py` | porcentaje sin nota localizada: Centro, sur y oriente |
| `perfilNororienteN` | `60` | `analisis/a09_cifras/cifras_perfil.py` | víctimas del núcleo: Nororiente |
| `perfilNororienteSin` | `13` | `analisis/a09_cifras/cifras_perfil.py` | sin nota localizada: Nororiente |
| `perfilNororientePct` | `21{,}7` | `analisis/a09_cifras/cifras_perfil.py` | porcentaje sin nota localizada: Nororiente |
| `perfilLiderN` | `348` | `analisis/a09_cifras/cifras_perfil.py` | víctimas del núcleo: Líder social |
| `perfilLiderSin` | `55` | `analisis/a09_cifras/cifras_perfil.py` | sin nota localizada: Líder social |
| `perfilLiderPct` | `15{,}8` | `analisis/a09_cifras/cifras_perfil.py` | porcentaje sin nota localizada: Líder social |
| `perfilFirmanteN` | `70` | `analisis/a09_cifras/cifras_perfil.py` | víctimas del núcleo: Firmante del Acuerdo |
| `perfilFirmanteSin` | `9` | `analisis/a09_cifras/cifras_perfil.py` | sin nota localizada: Firmante del Acuerdo |
| `perfilFirmantePct` | `12{,}9` | `analisis/a09_cifras/cifras_perfil.py` | porcentaje sin nota localizada: Firmante del Acuerdo |
| `perfilCapitalN` | `57` | `analisis/a09_cifras/cifras_perfil.py` | víctimas del núcleo: Capital de departamento |
| `perfilCapitalSin` | `5` | `analisis/a09_cifras/cifras_perfil.py` | sin nota localizada: Capital de departamento |
| `perfilCapitalPct` | `8{,}8` | `analisis/a09_cifras/cifras_perfil.py` | porcentaje sin nota localizada: Capital de departamento |
| `perfilNoCapitalN` | `361` | `analisis/a09_cifras/cifras_perfil.py` | víctimas del núcleo: Otro municipio |
| `perfilNoCapitalSin` | `59` | `analisis/a09_cifras/cifras_perfil.py` | sin nota localizada: Otro municipio |
| `perfilNoCapitalPct` | `16{,}3` | `analisis/a09_cifras/cifras_perfil.py` | porcentaje sin nota localizada: Otro municipio |
| `perfilHechoUnaN` | `386` | `analisis/a09_cifras/cifras_perfil.py` | víctimas del núcleo: Con una víctima |
| `perfilHechoUnaSin` | `64` | `analisis/a09_cifras/cifras_perfil.py` | sin nota localizada: Con una víctima |
| `perfilHechoUnaPct` | `16{,}6` | `analisis/a09_cifras/cifras_perfil.py` | porcentaje sin nota localizada: Con una víctima |
| `perfilHechoVariasN` | `32` | `analisis/a09_cifras/cifras_perfil.py` | víctimas del núcleo: Con dos o más víctimas |
| `perfilHechoVariasSin` | `0` | `analisis/a09_cifras/cifras_perfil.py` | sin nota localizada: Con dos o más víctimas |
| `perfilHechoVariasPct` | `0{,}0` | `analisis/a09_cifras/cifras_perfil.py` | porcentaje sin nota localizada: Con dos o más víctimas |
| `jugMatrices` | `188` | `analisis/a02_red/20_juguete.py` | enumeración completa |
| `jugNodfObs` | `60{,}19` | `analisis/a02_red/20_juguete.py` | observado (máximo) |
| `jugNodfMedia` | `55{,}38` | `analisis/a02_red/20_juguete.py` | media de la distribución exacta |
| `jugNodfMin` | `45{,}06` | `analisis/a02_red/20_juguete.py` | mínimo de la distribución exacta |
| `jugLlegan` | `24` | `analisis/a02_red/20_juguete.py` | matrices con NODF mayor o igual |
| `jugP` | `0{,}128` | `analisis/a02_red/20_juguete.py` | p exacto de una cola, llegan / matrices |
| `jugParComunes` | `2` | `analisis/a02_red/20_juguete.py` | par a mano: medios compartidos |
| `jugParAporte` | `100{,}0` | `analisis/a02_red/20_juguete.py` | par a mano: aporte al NODF |
| `escCeroNodfVicMedia` | `26{,}05` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), media |
| `escCeroNodfVicDe` | `0{,}539` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), de |
| `escCeroNodfVicInf` | `24{,}98` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), q025 |
| `escCeroNodfVicSup` | `27{,}13` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), q975 |
| `escCeroNodfVicObs` | `56{,}20` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), observado |
| `escCeroNodfVicZ` | `56{,}0` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), z |
| `escCeroNodfMedMedia` | `24{,}08` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), media |
| `escCeroNodfMedDe` | `0{,}856` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), de |
| `escCeroNodfMedInf` | `22{,}29` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), q025 |
| `escCeroNodfMedSup` | `25{,}63` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), q975 |
| `escCeroNodfMedObs` | `68{,}33` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), observado |
| `escCeroNodfMedZ` | `51{,}7` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), z |
| `escCeroHomHechoMedia` | `0{,}0005` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), media |
| `escCeroHomHechoDe` | `0{,}00015` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), de |
| `escCeroHomHechoInf` | `0{,}0002` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), q025 |
| `escCeroHomHechoSup` | `0{,}0008` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), q975 |
| `escCeroHomHechoObs` | `0{,}0022` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), observado |
| `escCeroHomHechoZ` | `12{,}1` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), z |
| `escCeroHomRegionMedia` | `0{,}221` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), media |
| `escCeroHomRegionDe` | `0{,}0041` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), de |
| `escCeroHomRegionInf` | `0{,}214` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), q025 |
| `escCeroHomRegionSup` | `0{,}230` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), q975 |
| `escCeroHomRegionObs` | `0{,}233` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), observado |
| `escCeroHomRegionZ` | `2{,}8` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), z |
| `escCeroCercaniaMedia` | `22{,}5` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), media |
| `escCeroCercaniaDe` | `4{,}02` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), de |
| `escCeroCercaniaInf` | `15{,}0` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), q025 |
| `escCeroCercaniaSup` | `30{,}0` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), q975 |
| `escCeroCercaniaObs` | `44{,}0` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), observado |
| `escCeroCercaniaZ` | `5{,}3` | `analisis/a02_red/21_escalera.R` | peldaño 0 (densidad), z |
| `escUnoNodfVicMedia` | `41{,}83` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), media |
| `escUnoNodfVicDe` | `0{,}875` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), de |
| `escUnoNodfVicInf` | `40{,}06` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), q025 |
| `escUnoNodfVicSup` | `43{,}58` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), q975 |
| `escUnoNodfVicObs` | `56{,}20` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), observado |
| `escUnoNodfVicZ` | `16{,}4` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), z |
| `escUnoNodfMedMedia` | `34{,}44` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), media |
| `escUnoNodfMedDe` | `2{,}679` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), de |
| `escUnoNodfMedInf` | `29{,}49` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), q025 |
| `escUnoNodfMedSup` | `40{,}01` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), q975 |
| `escUnoNodfMedObs` | `68{,}33` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), observado |
| `escUnoNodfMedZ` | `12{,}7` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), z |
| `escUnoHomHechoMedia` | `0{,}0005` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), media |
| `escUnoHomHechoDe` | `0{,}00012` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), de |
| `escUnoHomHechoInf` | `0{,}0003` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), q025 |
| `escUnoHomHechoSup` | `0{,}0007` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), q975 |
| `escUnoHomHechoObs` | `0{,}0022` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), observado |
| `escUnoHomHechoZ` | `14{,}2` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), z |
| `escUnoHomRegionMedia` | `0{,}221` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), media |
| `escUnoHomRegionDe` | `0{,}0034` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), de |
| `escUnoHomRegionInf` | `0{,}215` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), q025 |
| `escUnoHomRegionSup` | `0{,}228` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), q975 |
| `escUnoHomRegionObs` | `0{,}233` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), observado |
| `escUnoHomRegionZ` | `3{,}4` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), z |
| `escUnoCercaniaMedia` | `22{,}3` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), media |
| `escUnoCercaniaDe` | `3{,}77` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), de |
| `escUnoCercaniaInf` | `15{,}0` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), q025 |
| `escUnoCercaniaSup` | `30{,}0` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), q975 |
| `escUnoCercaniaObs` | `44{,}0` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), observado |
| `escUnoCercaniaZ` | `5{,}8` | `analisis/a02_red/21_escalera.R` | peldaño 1 (apertura del medio), z |
| `escDosNodfVicMedia` | `32{,}53` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), media |
| `escDosNodfVicDe` | `0{,}249` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), de |
| `escDosNodfVicInf` | `32{,}06` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), q025 |
| `escDosNodfVicSup` | `33{,}05` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), q975 |
| `escDosNodfVicObs` | `56{,}20` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), observado |
| `escDosNodfVicZ` | `95{,}2` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), z |
| `escDosNodfMedMedia` | `32{,}19` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), media |
| `escDosNodfMedDe` | `0{,}944` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), de |
| `escDosNodfMedInf` | `30{,}02` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), q025 |
| `escDosNodfMedSup` | `33{,}68` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), q975 |
| `escDosNodfMedObs` | `68{,}33` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), observado |
| `escDosNodfMedZ` | `38{,}3` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), z |
| `escDosHomHechoMedia` | `0{,}0021` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), media |
| `escDosHomHechoDe` | `0{,}00010` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), de |
| `escDosHomHechoInf` | `0{,}0020` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), q025 |
| `escDosHomHechoSup` | `0{,}0024` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), q975 |
| `escDosHomHechoObs` | `0{,}0022` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), observado |
| `escDosHomHechoZ` | `0{,}8` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), z |
| `escDosHomRegionMedia` | `0{,}223` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), media |
| `escDosHomRegionDe` | `0{,}0013` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), de |
| `escDosHomRegionInf` | `0{,}221` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), q025 |
| `escDosHomRegionSup` | `0{,}226` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), q975 |
| `escDosHomRegionObs` | `0{,}233` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), observado |
| `escDosHomRegionZ` | `7{,}6` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), z |
| `escDosCercaniaMedia` | `20{,}3` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), media |
| `escDosCercaniaDe` | `3{,}68` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), de |
| `escDosCercaniaInf` | `13{,}0` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), q025 |
| `escDosCercaniaSup` | `28{,}0` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), q975 |
| `escDosCercaniaObs` | `44{,}0` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), observado |
| `escDosCercaniaZ` | `6{,}4` | `analisis/a02_red/21_escalera.R` | peldaño 2 (propensión de la víctima), z |
| `escTresNodfVicMedia` | `56{,}97` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), media |
| `escTresNodfVicDe` | `0{,}294` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), de |
| `escTresNodfVicInf` | `56{,}35` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), q025 |
| `escTresNodfVicSup` | `57{,}50` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), q975 |
| `escTresNodfVicObs` | `56{,}20` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), observado |
| `escTresNodfVicZ` | `$-$2{,}6` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), z |
| `escTresNodfMedMedia` | `61{,}98` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), media |
| `escTresNodfMedDe` | `3{,}686` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), de |
| `escTresNodfMedInf` | `53{,}16` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), q025 |
| `escTresNodfMedSup` | `67{,}33` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), q975 |
| `escTresNodfMedObs` | `68{,}33` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), observado |
| `escTresNodfMedZ` | `1{,}7` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), z |
| `escTresHomHechoMedia` | `0{,}0018` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), media |
| `escTresHomHechoDe` | `0{,}00006` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), de |
| `escTresHomHechoInf` | `0{,}0017` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), q025 |
| `escTresHomHechoSup` | `0{,}0019` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), q975 |
| `escTresHomHechoObs` | `0{,}0022` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), observado |
| `escTresHomHechoZ` | `6{,}8` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), z |
| `escTresHomRegionMedia` | `0{,}223` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), media |
| `escTresHomRegionDe` | `0{,}0013` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), de |
| `escTresHomRegionInf` | `0{,}221` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), q025 |
| `escTresHomRegionSup` | `0{,}226` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), q975 |
| `escTresHomRegionObs` | `0{,}233` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), observado |
| `escTresHomRegionZ` | `7{,}3` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), z |
| `escTresCercaniaMedia` | `20{,}9` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), media |
| `escTresCercaniaDe` | `2{,}99` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), de |
| `escTresCercaniaInf` | `15{,}0` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), q025 |
| `escTresCercaniaSup` | `27{,}0` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), q975 |
| `escTresCercaniaObs` | `44{,}0` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), observado |
| `escTresCercaniaZ` | `7{,}7` | `analisis/a02_red/21_escalera.R` | peldaño 3 (ambos grados), z |
| `escHechoNodfVicMedia` | `56{,}48` | `analisis/a02_red/21_escalera.R` | peldaño 4 (hecho como nodo), media |
| `escHechoNodfVicDe` | `0{,}299` | `analisis/a02_red/21_escalera.R` | peldaño 4 (hecho como nodo), de |
| `escHechoNodfVicInf` | `55{,}85` | `analisis/a02_red/21_escalera.R` | peldaño 4 (hecho como nodo), q025 |
| `escHechoNodfVicSup` | `57{,}02` | `analisis/a02_red/21_escalera.R` | peldaño 4 (hecho como nodo), q975 |
| `escHechoNodfVicObs` | `55{,}78` | `analisis/a02_red/21_escalera.R` | peldaño 4 (hecho como nodo), observado |
| `escHechoNodfVicZ` | `$-$2{,}4` | `analisis/a02_red/21_escalera.R` | peldaño 4 (hecho como nodo), z |
| `escHechoNodfMedMedia` | `62{,}87` | `analisis/a02_red/21_escalera.R` | peldaño 4 (hecho como nodo), media |
| `escHechoNodfMedDe` | `3{,}616` | `analisis/a02_red/21_escalera.R` | peldaño 4 (hecho como nodo), de |
| `escHechoNodfMedInf` | `53{,}98` | `analisis/a02_red/21_escalera.R` | peldaño 4 (hecho como nodo), q025 |
| `escHechoNodfMedSup` | `68{,}00` | `analisis/a02_red/21_escalera.R` | peldaño 4 (hecho como nodo), q975 |
| `escHechoNodfMedObs` | `68{,}97` | `analisis/a02_red/21_escalera.R` | peldaño 4 (hecho como nodo), observado |
| `escHechoNodfMedZ` | `1{,}7` | `analisis/a02_red/21_escalera.R` | peldaño 4 (hecho como nodo), z |
| `anioVeinticuatroVictimas` | `196` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, victimas, máscara de la red |
| `anioVeinticuatroHechos` | `192` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, hechos, máscara de la red |
| `anioVeinticuatroCeldasObs` | `1\,966` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, celdas_observadas, máscara de la red |
| `anioVeinticuatroAristas` | `463` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, aristas, máscara de la red |
| `anioVeinticuatroDensidad` | `0{,}236` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, densidad, máscara de la red |
| `anioVeinticuatroGradoMedio` | `2{,}36` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, grado_medio_victima, máscara de la red |
| `anioVeinticuatroGradoDe` | `1{,}89` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, grado_de_victima, máscara de la red |
| `anioVeinticuatroSinNota` | `29` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, sin_nota, máscara de la red |
| `anioVeinticuatroAsort` | `$-$0{,}30` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, asortatividad, máscara de la red |
| `anioVeinticuatroNodfVic` | `56{,}56` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, v_nodf_col, máscara de la red |
| `anioVeinticuatroNodfVicMedia` | `57{,}08` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, v_nodf_col, nulo de lazos (2000 redes), nulo_media |
| `anioVeinticuatroNodfVicZ` | `$-$1{,}2` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, v_nodf_col, nulo de lazos (2000 redes), z |
| `anioVeinticuatroNodfMed` | `67{,}85` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, v_nodf_fil, máscara de la red |
| `anioVeinticuatroNodfMedMedia` | `62{,}68` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, v_nodf_fil, nulo de lazos (2000 redes), nulo_media |
| `anioVeinticuatroNodfMedZ` | `1{,}6` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, v_nodf_fil, nulo de lazos (2000 redes), z |
| `anioVeinticuatroHomHecho` | `0{,}0009` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, hom_hecho, máscara de la red |
| `anioVeinticuatroHomHechoMedia` | `0{,}0008` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, hom_hecho, nulo de lazos (2000 redes), nulo_media |
| `anioVeinticuatroHomHechoZ` | `1{,}7` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, hom_hecho, nulo de lazos (2000 redes), z |
| `anioVeinticuatroHomRegion` | `0{,}238` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, hom_region, máscara de la red |
| `anioVeinticuatroHomRegionMedia` | `0{,}227` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, hom_region, nulo de lazos (2000 redes), nulo_media |
| `anioVeinticuatroHomRegionZ` | `5{,}1` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, hom_region, nulo de lazos (2000 redes), z |
| `anioVeinticuatroCercania` | `14` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, cercania, máscara de la red |
| `anioVeinticuatroCercaniaMedia` | `6{,}7` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, cercania, nulo de lazos (2000 redes), nulo_media |
| `anioVeinticuatroCercaniaZ` | `4{,}5` | `analisis/a02_red/22_tabla_por_anio.R` | 2024, cercania, nulo de lazos (2000 redes), z |
| `anioVeinticincoVictimas` | `222` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, victimas, máscara de la red |
| `anioVeinticincoHechos` | `206` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, hechos, máscara de la red |
| `anioVeinticincoCeldasObs` | `2\,344` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, celdas_observadas, máscara de la red |
| `anioVeinticincoAristas` | `579` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, aristas, máscara de la red |
| `anioVeinticincoDensidad` | `0{,}247` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, densidad, máscara de la red |
| `anioVeinticincoGradoMedio` | `2{,}61` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, grado_medio_victima, máscara de la red |
| `anioVeinticincoGradoDe` | `2{,}03` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, grado_de_victima, máscara de la red |
| `anioVeinticincoSinNota` | `35` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, sin_nota, máscara de la red |
| `anioVeinticincoAsort` | `$-$0{,}24` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, asortatividad, máscara de la red |
| `anioVeinticincoNodfVic` | `57{,}02` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, v_nodf_col, máscara de la red |
| `anioVeinticincoNodfVicMedia` | `58{,}27` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, v_nodf_col, nulo de lazos (2000 redes), nulo_media |
| `anioVeinticincoNodfVicZ` | `$-$3{,}2` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, v_nodf_col, nulo de lazos (2000 redes), z |
| `anioVeinticincoNodfMed` | `53{,}94` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, v_nodf_fil, máscara de la red |
| `anioVeinticincoNodfMedMedia` | `50{,}72` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, v_nodf_fil, nulo de lazos (2000 redes), nulo_media |
| `anioVeinticincoNodfMedZ` | `1{,}3` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, v_nodf_fil, nulo de lazos (2000 redes), z |
| `anioVeinticincoHomHecho` | `0{,}0068` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, hom_hecho, máscara de la red |
| `anioVeinticincoHomHechoMedia` | `0{,}0055` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, hom_hecho, nulo de lazos (2000 redes), nulo_media |
| `anioVeinticincoHomHechoZ` | `6{,}6` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, hom_hecho, nulo de lazos (2000 redes), z |
| `anioVeinticincoHomRegion` | `0{,}229` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, hom_region, máscara de la red |
| `anioVeinticincoHomRegionMedia` | `0{,}218` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, hom_region, nulo de lazos (2000 redes), nulo_media |
| `anioVeinticincoHomRegionZ` | `6{,}5` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, hom_region, nulo de lazos (2000 redes), z |
| `anioVeinticincoCercania` | `30` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, cercania, máscara de la red |
| `anioVeinticincoCercaniaMedia` | `14{,}2` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, cercania, nulo de lazos (2000 redes), nulo_media |
| `anioVeinticincoCercaniaZ` | `6{,}2` | `analisis/a02_red/22_tabla_por_anio.R` | 2025, cercania, nulo de lazos (2000 redes), z |
| `anioNucleoVictimas` | `418` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, victimas, máscara de la red |
| `anioNucleoHechos` | `398` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, hechos, máscara de la red |
| `anioNucleoCeldasObs` | `4\,310` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, celdas_observadas, máscara de la red |
| `anioNucleoAristas` | `1\,042` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, aristas, máscara de la red |
| `anioNucleoDensidad` | `0{,}242` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, densidad, máscara de la red |
| `anioNucleoGradoMedio` | `2{,}49` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, grado_medio_victima, máscara de la red |
| `anioNucleoGradoDe` | `1{,}97` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, grado_de_victima, máscara de la red |
| `anioNucleoSinNota` | `64` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, sin_nota, máscara de la red |
| `anioNucleoAsort` | `$-$0{,}27` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, asortatividad, máscara de la red |
| `anioNucleoNodfVic` | `56{,}20` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, v_nodf_col, máscara de la red |
| `anioNucleoNodfVicMedia` | `56{,}97` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, v_nodf_col, nulo de lazos (20000 redes), nulo_media |
| `anioNucleoNodfVicZ` | `$-$2{,}6` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, v_nodf_col, nulo de lazos (20000 redes), z |
| `anioNucleoNodfMed` | `68{,}33` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, v_nodf_fil, máscara de la red |
| `anioNucleoNodfMedMedia` | `61{,}98` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, v_nodf_fil, nulo de lazos (20000 redes), nulo_media |
| `anioNucleoNodfMedZ` | `1{,}7` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, v_nodf_fil, nulo de lazos (20000 redes), z |
| `anioNucleoHomHecho` | `0{,}0022` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, hom_hecho, máscara de la red |
| `anioNucleoHomHechoMedia` | `0{,}0018` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, hom_hecho, nulo de lazos (20000 redes), nulo_media |
| `anioNucleoHomHechoZ` | `6{,}8` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, hom_hecho, nulo de lazos (20000 redes), z |
| `anioNucleoHomRegion` | `0{,}233` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, hom_region, máscara de la red |
| `anioNucleoHomRegionMedia` | `0{,}223` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, hom_region, nulo de lazos (20000 redes), nulo_media |
| `anioNucleoHomRegionZ` | `7{,}3` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, hom_region, nulo de lazos (20000 redes), z |
| `anioNucleoCercania` | `44` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, cercania, máscara de la red |
| `anioNucleoCercaniaMedia` | `20{,}9` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, cercania, nulo de lazos (20000 redes), nulo_media |
| `anioNucleoCercaniaZ` | `7{,}7` | `analisis/a02_red/22_tabla_por_anio.R` | nucleo, cercania, nulo de lazos (20000 redes), z |
| `cotaInferiorMascaraRed` | `28` | `analisis/a01_base_y_cifra/c6_cota_mascara_red.py` | sin nota con las once celdas observadas |
| `sinNotaMascaraRed` | `64` | `analisis/a01_base_y_cifra/c6_cota_mascara_red.py` | sin nota con la máscara de la red |
| `celdasSinObservarMascaraRed` | `288` | `analisis/a01_base_y_cifra/c6_cota_mascara_red.py` | celdas sin observar |
| `aristasMascaraRed` | `1042` | `analisis/a01_base_y_cifra/c6_cota_mascara_red.py` | celdas con nota observadas |
| `nulB` | `20\,000` | `analisis/a09_cifras/cifras_pedidas.py` | redes del nulo de lazos, cuatro cadenas |
| `nulPorCadena` | `5\,000` | `analisis/a09_cifras/cifras_pedidas.py` | redes por cadena |
| `nulCalentamiento` | `60\,000` | `analisis/a09_cifras/cifras_pedidas.py` | pasos de calentamiento |
| `nulEntre` | `3\,000` | `analisis/a09_cifras/cifras_pedidas.py` | pasos entre redes guardadas |
| `nulPMin` | `0{,}0001` | `analisis/a09_cifras/cifras_pedidas.py` | valor p mínimo de dos colas, 2/(B + 1) |
| `nulLotes` | `20` | `analisis/a09_cifras/cifras_pedidas.py` | lotes del error de Monte Carlo |
| `famN` | `25` | `analisis/a09_cifras/cifras_pedidas.py` | contrastes de la familia F25 |
| `famNFija` | `24` | `analisis/a09_cifras/cifras_pedidas.py` | contrastes de la familia F24 (fijada antes) |
| `famBonf` | `0{,}002` | `analisis/a09_cifras/cifras_pedidas.py` | umbral de Bonferroni 0,05/m |
| `famHolmDenom` | `22` | `analisis/a09_cifras/cifras_pedidas.py` | denominador de Holm en el cuarto paso |
| `famHolmCuarto` | `0{,}00227` | `analisis/a09_cifras/cifras_pedidas.py` | umbral de Holm en el cuarto paso |
| `vdPSinRegHolm` | `0{,}051` | `analisis/a09_cifras/cifras_pedidas.py` | p de Holm, región sin regionales |
| `vdPSinRegEE` | `0{,}0005` | `analisis/a09_cifras/cifras_pedidas.py` | error de Monte Carlo del p por lotes |
| `redNodfObs` | `56{,}21` | `analisis/a09_cifras/cifras_pedidas.py` | NODF total observado |
| `redNodfNulo` | `56{,}97` | `analisis/a09_cifras/cifras_pedidas.py` | NODF total, media del nulo |
| `redNodfP` | `0{,}019` | `analisis/a09_cifras/cifras_pedidas.py` | NODF total, p de dos colas |
| `redNodfMedObs` | `68{,}33` | `analisis/a09_cifras/cifras_pedidas.py` | NODF entre medios observado |
| `redModularidadP` | `0{,}036` | `analisis/a09_cifras/cifras_pedidas.py` | modularidad de Barber sobre Louvain, p de dos colas |
| `fueraN` | `12` | `analisis/a09_cifras/cifras_pedidas.py` | estadísticos calculados fuera de la familia F25 |
| `fueraBonfTodos` | `0{,}00135` | `analisis/a09_cifras/cifras_pedidas.py` | umbral de Bonferroni con todos los estadísticos calculados |
| `fueraDistObs` | `353` | `analisis/a09_cifras/cifras_pedidas.py` | distancia media a Bogotá de las aristas de los nueve medios nacionales, km, observada |
| `fueraDistNulo` | `358` | `analisis/a09_cifras/cifras_pedidas.py` | distancia media a Bogotá de las aristas de los nueve medios nacionales, km, media del nulo |
| `fueraDistP` | `0{,}0008` | `analisis/a09_cifras/cifras_pedidas.py` | distancia a Bogotá, p de dos colas |
| `cercORSinMedioMin` | `7{,}1` | `analisis/a09_cifras/cifras_pedidas.py` | razón de odds de cercanía retirando cada medio, mínimo |
| `cercORSinMedioMax` | `16{,}3` | `analisis/a09_cifras/cifras_pedidas.py` | razón de odds de cercanía retirando cada medio, máximo |
| `cercBoot` | `1\,000` | `analisis/a09_cifras/cifras_pedidas.py` | réplicas por hechos completos |
| `cercORInfHechos` | `5{,}0` | `analisis/a09_cifras/cifras_pedidas.py` | razón de odds de cercanía, límite inferior por hechos |
| `gofB` | `500` | `analisis/a09_cifras/cifras_pedidas.py` | redes simuladas por modelo |
| `gofMdosSinNota` | `71{,}7` | `analisis/a09_cifras/cifras_pedidas.py` | M2, sin nota, media simulada |
| `gofMdosSinNotaLo` | `57{,}5` | `analisis/a09_cifras/cifras_pedidas.py` | M2, sin nota, percentil 2,5 |
| `gofMdosSinNotaHi` | `86{,}0` | `analisis/a09_cifras/cifras_pedidas.py` | M2, sin nota, percentil 97,5 |
| `gofMunoSinNota` | `17{,}1` | `analisis/a09_cifras/cifras_pedidas.py` | M1, sin nota, media simulada |
| `gofMdosCoinc` | `0{,}10` | `analisis/a09_cifras/cifras_pedidas.py` | M2, coincidencia dentro del hecho, media simulada |
| `gofMdosVar` | `2{,}30` | `analisis/a09_cifras/cifras_pedidas.py` | M2, varianza de la sociabilidad |
| `kappaBinInf` | `0{,}80` | `analisis/a09_cifras/cifras_pedidas.py` | kappa binario, límite inferior |
| `kappaBinSup` | `0{,}89` | `analisis/a09_cifras/cifras_pedidas.py` | kappa binario, límite superior |
| `kappaBoot` | `2\,000` | `analisis/a09_cifras/cifras_pedidas.py` | réplicas por hechos del kappa |
| `pdetBoot` | `5\,000` | `analisis/a09_cifras/cifras_pedidas.py` | réplicas por municipios de la brecha |
| `filaBoot` | `1\,000` | `analisis/a09_cifras/cifras_pedidas.py` | réplicas por hechos de la ganancia |
| `capBoot` | `500` | `analisis/a09_cifras/cifras_pedidas.py` | réplicas de víctimas del intervalo de cobertura de muestra |
| `instBoot` | `2\,000` | `analisis/a09_cifras/cifras_pedidas.py` | réplicas de víctimas de la razón del instrumento |
| `jugMediaNula` | `55{,}38` | `analisis/a09_cifras/cifras_pedidas.py` | media de la distribución exacta del NODF |
| `jugMasAltas` | `24` | `analisis/a09_cifras/cifras_pedidas.py` | matrices con NODF mayor o igual al observado |
| `tabVicUno` | `196` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, victimas |
| `tabHecUno` | `192` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, hechos |
| `tabObsUno` | `1\,966` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, celdas_observadas |
| `tabAriUno` | `463` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, aristas |
| `tabDenUno` | `0{,}236` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, densidad |
| `tabGmeUno` | `2{,}36` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, grado_medio_victima |
| `tabGdeUno` | `1{,}89` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, grado_de_victima |
| `tabSinUno` | `29` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, sin_nota |
| `tabAsoUno` | `$-$0{,}305` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, asortatividad |
| `tabNodfVUno` | `56{,}56` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, v_nodf_col |
| `tabNodfVNuloUno` | `57{,}08` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, v_nodf_col, media del nulo |
| `tabNodfVZUno` | `$-$1{,}2` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, v_nodf_col, z |
| `tabNodfMUno` | `67{,}85` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, v_nodf_fil |
| `tabNodfMNuloUno` | `62{,}68` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, v_nodf_fil, media del nulo |
| `tabNodfMZUno` | `1{,}6` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, v_nodf_fil, z |
| `tabHheZUno` | `1{,}7` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, hom_hecho, z |
| `tabHreZUno` | `5{,}1` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, hom_region, z |
| `tabCerUno` | `14` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, cercania |
| `tabCerNuloUno` | `6{,}7` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, cercania, media del nulo |
| `tabCerZUno` | `4{,}5` | `analisis/a09_cifras/cifras_pedidas.py` | 2024, cercania, z |
| `tabVicDos` | `222` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, victimas |
| `tabHecDos` | `206` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, hechos |
| `tabObsDos` | `2\,344` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, celdas_observadas |
| `tabAriDos` | `579` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, aristas |
| `tabDenDos` | `0{,}247` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, densidad |
| `tabGmeDos` | `2{,}61` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, grado_medio_victima |
| `tabGdeDos` | `2{,}03` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, grado_de_victima |
| `tabSinDos` | `35` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, sin_nota |
| `tabAsoDos` | `$-$0{,}244` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, asortatividad |
| `tabNodfVDos` | `57{,}02` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, v_nodf_col |
| `tabNodfVNuloDos` | `58{,}27` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, v_nodf_col, media del nulo |
| `tabNodfVZDos` | `$-$3{,}2` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, v_nodf_col, z |
| `tabNodfMDos` | `53{,}94` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, v_nodf_fil |
| `tabNodfMNuloDos` | `50{,}72` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, v_nodf_fil, media del nulo |
| `tabNodfMZDos` | `1{,}3` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, v_nodf_fil, z |
| `tabHheZDos` | `6{,}6` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, hom_hecho, z |
| `tabHreZDos` | `6{,}5` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, hom_region, z |
| `tabCerDos` | `30` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, cercania |
| `tabCerNuloDos` | `14{,}2` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, cercania, media del nulo |
| `tabCerZDos` | `6{,}2` | `analisis/a09_cifras/cifras_pedidas.py` | 2025, cercania, z |
| `tabVicNuc` | `418` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, victimas |
| `tabHecNuc` | `398` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, hechos |
| `tabObsNuc` | `4\,310` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, celdas_observadas |
| `tabAriNuc` | `1\,042` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, aristas |
| `tabDenNuc` | `0{,}242` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, densidad |
| `tabGmeNuc` | `2{,}49` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, grado_medio_victima |
| `tabGdeNuc` | `1{,}97` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, grado_de_victima |
| `tabSinNuc` | `64` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, sin_nota |
| `tabAsoNuc` | `$-$0{,}267` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, asortatividad |
| `tabNodfVNuc` | `56{,}20` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, v_nodf_col |
| `tabNodfVNuloNuc` | `56{,}97` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, v_nodf_col, media del nulo |
| `tabNodfVZNuc` | `$-$2{,}6` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, v_nodf_col, z |
| `tabNodfMNuc` | `68{,}33` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, v_nodf_fil |
| `tabNodfMNuloNuc` | `61{,}98` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, v_nodf_fil, media del nulo |
| `tabNodfMZNuc` | `1{,}7` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, v_nodf_fil, z |
| `tabHheZNuc` | `6{,}8` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, hom_hecho, z |
| `tabHreZNuc` | `7{,}3` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, hom_region, z |
| `tabCerNuc` | `44` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, cercania |
| `tabCerNuloNuc` | `20{,}9` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, cercania, media del nulo |
| `tabCerZNuc` | `7{,}7` | `analisis/a09_cifras/cifras_pedidas.py` | nucleo, cercania, z |
| `tabRedesAnio` | `2\,000` | `analisis/a09_cifras/cifras_pedidas.py` | redes del nulo por año |
| `nulRedesAnio` | `2\,000` | `analisis/a09_cifras/cifras_pedidas.py` | redes del nulo por año (nombre del artículo) |
| `escNodfDensidad` | `26{,}0` | `analisis/a09_cifras/cifras_pedidas.py` | NODF entre víctimas, peldaño 0, media |
| `escNodfApertura` | `41{,}8` | `analisis/a09_cifras/cifras_pedidas.py` | NODF entre víctimas, peldaño 1, media |
| `escNodfVictima` | `32{,}5` | `analisis/a09_cifras/cifras_pedidas.py` | NODF entre víctimas, peldaño 2, media |
| `escHechoVictimaZ` | `0{,}8` | `analisis/a09_cifras/cifras_pedidas.py` | homofilia por hecho, peldaño 2, z |
