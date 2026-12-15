"""Paso 2: búsqueda dirigida de literatura nueva (solo términos del tema y datos bibliográficos de obras académicas).

Para cada objetivo: búsqueda bibliográfica en Crossref (3 candidatos) y, para el mejor, metadatos y resumen en OpenAlex.
Salida acumulativa: ../trabajo/nuevas_crudo.json. Uso: python -I -X utf8 busca_nuevas.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import red  # noqa: E402
from verifica_bib import resume_cr  # noqa: E402
from bibutil import parecido  # noqa: E402

TRAB = os.path.join(os.path.dirname(AQUI), "trabajo")
SAL = os.path.join(TRAB, "nuevas_crudo.json")

# clave propuesta: (tema, consulta bibliográfica, título esperado para medir el parecido)
OBJETIVOS = {
    # Selección de noticias y víctimas
    "harcup2001": ("noticias", "What is news? Galtung and Ruge revisited Harcup O'Neill 2001 Journalism Studies", "What is news? Galtung and Ruge revisited"),
    "harcup2017": ("noticias", "What is news? News values revisited (again) Harcup O'Neill 2017", "What is News? News values revisited (again)"),
    "shoemaker2009": ("noticias", "Gatekeeping Theory Shoemaker Vos 2009", "Gatekeeping Theory"),
    "shoemaker2014": ("noticias", "Mediating the Message in the 21st Century: A Media Sociology Perspective Shoemaker Reese", "Mediating the Message in the 21st Century"),
    "peelo2004": ("noticias", "Newspaper reporting and the public construction of homicide Peelo 2004 British Journal of Criminology", "Newspaper reporting and the public construction of homicide"),
    "chermak1995": ("noticias", "Victims in the News: Crime and the American News Media Chermak", "Victims in the News"),
    "christie1986": ("noticias", "The ideal victim Christie 1986 From Crime Policy to Victim Policy", "The Ideal Victim"),
    "sommers2016": ("noticias", "Missing white woman syndrome: an empirical analysis of race and gender disparities in online news coverage of missing persons", "Missing White Woman Syndrome"),
    "butler2009": ("noticias", "Frames of War: When Is Life Grievable? Butler", "Frames of War"),
    # Datos de eventos tomados de prensa
    "oliver1999": ("eventos", "How events enter the public sphere: conflict, location, and sponsorship in local newspaper coverage of public events Oliver Myers", "How Events Enter the Public Sphere"),
    "oliver2000": ("eventos", "Political processes and local newspaper coverage of protest events Oliver Maney 2000", "Political Processes and Local Newspaper Coverage of Protest Events"),
    "woolley2000": ("eventos", "Using media-based data in studies of politics Woolley 2000 American Journal of Political Science", "Using Media-Based Data in Studies of Politics"),
    "davenport2010": ("eventos", "Media Bias, Perspective, and State Repression: The Black Panther Party Davenport", "Media Bias, Perspective, and State Repression"),
    "kalyvas2004": ("eventos", "The urban bias in research on civil wars Kalyvas Security Studies", "The urban bias in research on civil wars"),
    "hammond2014": ("eventos", "Using machine-coded event data for the micro-level study of political violence Hammond Weidmann", "Using machine-coded event data for the micro-level study of political violence"),
    "croicu2017": ("eventos", "Communication technology and reports on political violence Croicu Kreutz", "Communication Technology and Reports on Political Violence"),
    "weidmann2015": ("eventos", "On the accuracy of media-based conflict event data Weidmann", "On the Accuracy of Media-based Conflict Event Data"),
    "raleigh2010": ("eventos", "Introducing ACLED: An Armed Conflict Location and Event Dataset Raleigh", "Introducing ACLED"),
    "wang2016gdelt": ("eventos", "Growing pains for global monitoring of societal events Wang Kennedy Lazer Ramakrishnan Science", "Growing pains for global monitoring of societal events"),
    "dietrich2020": ("eventos", "Known unknowns: media bias in the reporting of political violence Dietrich Eck", "Known unknowns: media bias in the reporting of political violence"),
    "borzyskowski2021": ("eventos", "Systematic measurement error in election violence data: causes and consequences von Borzyskowski Wahman", "Systematic Measurement Error in Election Violence Data"),
    "demarest2018": ("eventos", "The study of violence and social unrest in Africa: a comparative analysis of three conflict event datasets Demarest Langer", "The Study of Violence and Social Unrest in Africa"),
    "price2014": ("eventos", "Big data, selection bias, and the statistical patterns of mortality in conflict Price Ball", "Big Data, Selection Bias, and the Statistical Patterns of Mortality in Conflict"),
    "jager2015": ("eventos", "Weidmann Rød 2015 Making uncertainty explicit: separating reports and events in the coding of violence and contention", "Making uncertainty explicit"),
    # Captura y recaptura, listas múltiples
    "lum2010casanare": ("mse", "Measuring elusive populations with Bayesian model averaging for multiple systems estimation: a case study on lethal violations in Casanare", "Measuring Elusive Populations with Bayesian Model Averaging for Multiple Systems Estimation"),
    "bird2018": ("mse", "Multiple systems estimation (or capture-recapture estimation) to inform public policy Bird King Annual Review", "Multiple Systems Estimation (or Capture-Recapture Estimation) to Inform Public Policy"),
    "manrique2013ccc": ("mse", "Multiple systems estimation techniques for estimating casualties in armed conflicts Manrique-Vallier Price Gohdes", "Multiple Systems Estimation Techniques for Estimating Casualties in Armed Conflicts"),
    "seybolt2013": ("mse", "Counting Civilian Casualties: An Introduction to Recording and Estimating Nonmilitary Deaths in Conflict", "Counting Civilian Casualties"),
    "price2015syria": ("mse", "Documents of war: understanding the Syrian conflict Price Gohdes Ball Significance", "Documents of war: Understanding the Syrian conflict"),
    "hui1980": ("medicion", "Estimating the error rates of diagnostic tests Hui Walter 1980 Biometrics", "Estimating the Error Rates of Diagnostic Tests"),
    "mackenzie2002": ("medicion", "Estimating site occupancy rates when detection probabilities are less than one MacKenzie 2002 Ecology", "Estimating site occupancy rates when detection probabilities are less than one"),
    "joseph1995": ("medicion", "Bayesian estimation of disease prevalence and the parameters of diagnostic tests in the absence of a gold standard Joseph", "Bayesian Estimation of Disease Prevalence and the Parameters of Diagnostic Tests in the Absence of a Gold Standard"),
    # Líderes sociales en Colombia
    "prem2022": ("lideres", "Selective civilian targeting: the unintended consequences of partial peace Prem Rivera Romero Vargas", "Selective Civilian Targeting: The Unintended Consequences of Partial Peace"),
    # Redes bipartitas y nulos
    "ulrich2009": ("redes", "A consumer's guide to nestedness analysis Ulrich Almeida-Neto Gotelli Oikos", "A consumer's guide to nestedness analysis"),
    "bascompte2003": ("redes", "The nested assembly of plant-animal mutualistic networks Bascompte 2003 PNAS", "The nested assembly of plant-animal mutualistic networks"),
    "gotelli2000": ("redes", "Null model analysis of species co-occurrence patterns Gotelli 2000 Ecology", "Null model analysis of species co-occurrence patterns"),
    "saracco2015": ("redes", "Randomizing bipartite networks: the case of the World Trade Web Saracco Scientific Reports", "Randomizing bipartite networks: the case of the World Trade Web"),
    "saracco2017": ("redes", "Inferring monopartite projections of bipartite networks: an entropy-based approach Saracco", "Inferring monopartite projections of bipartite networks: an entropy-based approach"),
    "neal2014": ("redes", "The backbone of bipartite projections: inferring relationships from co-authorship co-sponsorship co-attendance Neal Social Networks", "The backbone of bipartite projections"),
    "neal2021": ("redes", "Comparing alternatives to the fixed degree sequence model for extracting the backbone of bipartite projections Neal Domagalski Sagan", "Comparing alternatives to the fixed degree sequence model for extracting the backbone of bipartite projections"),
    "zweig2011": ("redes", "A systematic approach to the one-mode projection of bipartite graphs Zweig Kaufmann", "A systematic approach to the one-mode projection of bipartite graphs"),
    "beckett2016": ("redes", "Improved community detection in weighted bipartite networks Beckett Royal Society Open Science", "Improved community detection in weighted bipartite networks"),
    "besag1989": ("redes", "Generalized Monte Carlo significance tests Besag Clifford 1989 Biometrika", "Generalized Monte Carlo significance tests"),
    "chen2005sis": ("redes", "Sequential Monte Carlo methods for statistical analysis of tables Chen Diaconis Holmes Liu", "Sequential Monte Carlo Methods for Statistical Analysis of Tables"),
    "hunter2008gof": ("redes", "Goodness of fit of social network models Hunter Goodreau Handcock 2008", "Goodness of Fit of Social Network Models"),
    "fosdick2018": ("redes", "Configuring random graph models with fixed degree sequences Fosdick Larremore Nishimura Ugander SIAM Review", "Configuring Random Graph Models with Fixed Degree Sequences"),
    "butts2003": ("redes", "Network inference, error, and informant (in)accuracy: a Bayesian approach Butts Social Networks", "Network inference, error, and informant (in)accuracy: a Bayesian approach"),
    "newman2018noisy": ("redes", "Network structure from rich but noisy data Newman Nature Physics", "Network structure from rich but noisy data"),
    "young2020": ("redes", "Bayesian inference of network structure from unreliable data Young Cantwell Newman", "Bayesian inference of network structure from unreliable data"),
    "mccullagh2000": ("redes", "Resampling and exchangeable arrays McCullagh Bernoulli 2000", "Resampling and exchangeable arrays"),
    "owen2007": ("redes", "The pigeonhole bootstrap Owen Annals of Applied Statistics", "The pigeonhole bootstrap"),
    "rasch1960": ("redes", "Probabilistic models for some intelligence and attainment tests Rasch", "Probabilistic models for some intelligence and attainment tests"),
    # Anotación con modelos de lenguaje
    "gilardi2023": ("llm", "outperforms crowd workers for text-annotation tasks Gilardi Alizadeh Kubli PNAS", "outperforms crowd workers for text-annotation tasks"),
    "ziems2024": ("llm", "Can large language models transform computational social science? Ziems Computational Linguistics", "Can Large Language Models Transform Computational Social Science?"),
    "angelopoulos2023": ("llm", "Prediction-powered inference Angelopoulos Bates Fannjiang Jordan Zrnic Science", "Prediction-powered inference"),
    "egami2023": ("llm", "Using imperfect surrogates for downstream inference: design-based supervised learning for social science applications of large language models Egami", "Using Imperfect Surrogates for Downstream Inference"),
    "grimmer2013": ("llm", "Text as data: the promise and pitfalls of automatic content analysis methods for political texts Grimmer Stewart", "Text as Data: The Promise and Pitfalls of Automatic Content Analysis Methods for Political Texts"),
    "tornberg2024": ("llm", "Best practices for text annotation with large language models Törnberg", "Best Practices for Text Annotation with Large Language Models"),
    "pangakis2023": ("llm", "Automated annotation with generative AI requires validation Pangakis Wolken Fasching", "Automated Annotation with Generative AI Requires Validation"),
    "fong2021": ("llm", "Machine learning predictions as regression covariates Fong Tyler Political Analysis", "Machine Learning Predictions as Regression Covariates"),
    # Comparaciones por pares
    "turner2012": ("pares", "Bradley-Terry models in R: the BradleyTerry2 package Turner Firth Journal of Statistical Software", "Bradley-Terry Models in R: The BradleyTerry2 Package"),
    "westfall1993": ("pares", "Resampling-Based Multiple Testing: Examples and Methods for p-Value Adjustment Westfall Young", "Resampling-Based Multiple Testing"),
}


def main():
    sal = json.load(open(SAL, encoding="utf-8")) if os.path.exists(SAL) else {}
    for k, (tema, q, esperado) in OBJETIVOS.items():
        if k in sal:
            continue
        cands = [resume_cr(x) for x in red.crossref_busca(q, 3, proposito="buscar literatura: " + tema)]
        mejor, ps = None, 0
        for c in cands:
            p = parecido(esperado, (c["titulo"] or "") + " " + (c.get("subtitulo") or ""))
            if p > ps:
                mejor, ps = c, p
        oa = None
        if mejor and ps >= 0.5 and mejor.get("doi"):
            w = red.openalex_doi(mejor["doi"], proposito="leer resumen: " + tema)
            if w:
                oa = {"resumen": red.resumen_openalex(w), "citas": w.get("cited_by_count"),
                      "oa_titulo": w.get("title"), "acceso_abierto": (w.get("open_access") or {}).get("is_oa")}
        sal[k] = {"tema": tema, "consulta": q, "parecido": round(ps, 2), "mejor": mejor, "openalex": oa,
                  "candidatos": [(c["titulo"], c["doi"], c["anio_issued"]) for c in cands]}
        json.dump(sal, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(sal), "objetivos")


if __name__ == "__main__":
    main()
