// V2: núcleos en C++ de las dos cadenas del nulo de márgenes fijos con celdas sin observar fijas.
// Son traducciones de las funciones de R del proyecto, con el mismo movimiento y la misma probabilidad de propuesta:
//   curveball_pasos  <- c04_paso (entrega_v13/calculo/c04/calculo.R; copia en reanalisis/comun.R, líneas 16-23)
//   lazos_pasos      <- el bucle de c04_dc_cadena (entrega_v13/calculo/c04/nulo_dos_cadenas.R, líneas 56-71)
// Filas = medios, columnas = nodos. X entero 0/1 (las celdas sin observar valen 0), O lógico (TRUE = observada).
// Generador: el de R (set.seed lo controla). Índices 0 en C++.
// lazos_pasos admite además un modo de ascenso (signo = +1 o -1): acepta solo movimientos que no empeoran
// signo * sum(W * X). Sirve para construir inicios dispersos; con signo = 0 es la cadena.
#include <Rcpp.h>
using namespace Rcpp;

static inline int azar(int n) {           // entero uniforme en 0..n-1
  int k = (int) (R::unif_rand() * n);
  return k >= n ? n - 1 : k;
}

// [[Rcpp::export]]
IntegerMatrix curveball_pasos(IntegerMatrix X0, LogicalMatrix O, int pasos) {
  IntegerMatrix X = clone(X0);
  int m = X.nrow(), n = X.ncol();
  std::vector<int> P; P.reserve(n); std::vector<int> sa, sb; sa.reserve(n); sb.reserve(n);
  for (int t = 0; t < pasos; t++) {
    int a = azar(m); int b = azar(m - 1); if (b >= a) b++;
    sa.clear(); sb.clear();
    for (int j = 0; j < n; j++) {
      if (X(a, j) == 1 && X(b, j) == 0 && O(b, j)) sa.push_back(j);
      else if (X(b, j) == 1 && X(a, j) == 0 && O(a, j)) sb.push_back(j);
    }
    if (sa.empty() || sb.empty()) continue;
    P.clear(); P.insert(P.end(), sa.begin(), sa.end()); P.insert(P.end(), sb.begin(), sb.end());
    int np = P.size(), na = sa.size();
    for (int k = 0; k < na; k++) { int r = k + azar(np - k); std::swap(P[k], P[r]); }   // subconjunto al azar de tamaño na
    for (int k = 0; k < np; k++) { X(a, P[k]) = (k < na) ? 1 : 0; X(b, P[k]) = (k < na) ? 0 : 1; }
  }
  return X;
}

// Lazos aplanados: para la entrada e (un ciclo de medios), eg[e] = grado g, eoff[e] = desplazamiento en ciclo, sig, tstart y
// tlen; el tramo k de la entrada e tiene sus nodos candidatos en nodos[tstart[eoff[e]+k] .. + tlen[eoff[e]+k] - 1].
// [[Rcpp::export]]
List lazos_pasos(IntegerMatrix X0, LogicalMatrix O, int pasos, int de_dos,
                 IntegerVector eg, IntegerVector eoff, IntegerVector ciclo, IntegerVector sig,
                 IntegerVector tstart, IntegerVector tlen, IntegerVector nodos,
                 NumericMatrix W, int signo) {
  IntegerMatrix X = clone(X0);
  int m = X.nrow(), n = X.ncol(), nL = eg.size();
  double cnt[4] = {0, 0, 0, 0};
  std::vector<int> ia, ib; ia.reserve(n); ib.reserve(n);
  std::vector<int> f(m + 1);
  for (int t = 0; t < pasos; t++) {
    for (int u = 0; u < de_dos; u++) {
      int a = azar(m); int b = azar(m - 1); if (b >= a) b++;
      ia.clear(); ib.clear();
      for (int j = 0; j < n; j++) { if (X(a, j) == 1) ia.push_back(j); if (X(b, j) == 1) ib.push_back(j); }
      if (!ia.empty() && !ib.empty()) {
        int i = ia[azar(ia.size())]; int j = ib[azar(ib.size())];
        if (X(a, j) == 0 && X(b, i) == 0 && O(a, j) && O(b, i)) {
          bool ok = true;
          if (signo != 0) { double d = W(b, i) + W(a, j) - W(a, i) - W(b, j); ok = signo * d >= 0; }
          if (ok) { X(a, i) = 0; X(b, i) = 1; X(b, j) = 0; X(a, j) = 1; cnt[1] += 1; }
        }
      }
      cnt[0] += 1;
    }
    if (nL > 0) {
      int e = azar(nL); int g = eg[e]; int o = eoff[e];
      for (int k = 0; k < g; k++) f[k] = nodos[tstart[o + k] + azar(tlen[o + k])];
      bool a1 = true, b0 = true, a0 = true, b1 = true;
      for (int k = 0; k < g; k++) {
        int va = X(ciclo[o + k], f[k]), vb = X(sig[o + k], f[k]);
        if (va != 1) a1 = false; if (va != 0) a0 = false; if (vb != 0) b0 = false; if (vb != 1) b1 = false;
      }
      int dir = 0; if (a1 && b0) dir = 1; else if (a0 && b1) dir = -1;
      if (dir != 0) {
        bool ok = true;
        if (signo != 0) { double d = 0; for (int k = 0; k < g; k++) d += W(sig[o + k], f[k]) - W(ciclo[o + k], f[k]); ok = signo * dir * d >= 0; }
        if (ok) {
          for (int k = 0; k < g; k++) { X(ciclo[o + k], f[k]) = dir == 1 ? 0 : 1; X(sig[o + k], f[k]) = dir == 1 ? 1 : 0; }
          cnt[3] += 1;
        }
      }
      cnt[2] += 1;
    }
  }
  return List::create(_["X"] = X, _["pasos"] = NumericVector::create(cnt[0], cnt[1], cnt[2], cnt[3]));
}
