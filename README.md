1. **Presentation of the project**
    1. **Idea and question that we ask about this project :** 
    The idea for this project originated with the election of Lula in Brazil, which sparked our interest in the economic challenges linking Europe and Brazil. 
    By way of context, Brazil joined a multilateral agreement in 1991 called Mercosur, which facilitates the trade of goods within Latin America. This agreement has recently been extended to Europe, and the extension will be implemented shortly.
    This topic is particularly interesting because the main criticisms of the extension concern its effects on beef and crop production in Europe. However, discussions rarely address its potential effects on Brazil’s workforce. To understand these effects and the challenges facing Brazilian workers, we decided to analyze the creation of Mercosur in Brazil.
    
    2. **On what ground are we going to conduct this analysis and what database are we going to use:**
    This analysis will be conducted using PNADC data. This choice is particularly relevant to the coding techniques we will use, as the dataset contains raw microdata that are difficult to read. However, choosing PNADC limits the relevance of our econometric analysis because the dataset covers only the period from 2012 to 2025. This choice seemed the most coherent because the purpose of this analysis is primarily to demonstrate the use of data rather than to conduct an empirical econometric analysis.
    We will also use a second dataset to create interactive descriptive statistics. This dataset comes from the Food and Agriculture Organization (FAO) and contains time-series data on beef production across countries. We will use it to illustrate the growth in beef production.
    3. **Presentation of data:**
    The PNADC database comes from the Brazilian Institute of Geography and Statistics (IBGE). It is a quarterly survey conducted in Brazil, and its data are publicly accessible. The survey began in 2012 and covers a representative sample of households across Brazil’s 27 states. It uses repeated cross-sections and includes information on employment, unemployment, industry, occupation, and formality, among other topics.
    We chose this database because it consists of 14 files, each covering one quarter of the survey. The data are provided as raw text in TXT files, with no delimiters or column names. Each line contains a 3,478-character string, and each variable is identified by its position in the string. The codebook documents these positions. Missing values are represented by spaces rather than specific codes.
    The database is very large approximately 50 GB and its format is highly specialized, so we thought it would be interesting to work with. Below is a list of the variables included in the data:
    
    Ano — year
    
    Trimestre — quarter
    
    UF — state (2-digit IBGE code)
    
    V1028 — person weight (use for every statistic)
    
    V2007 — sex (1 man, 2 woman)
    
    V2009 — age
    
    V2010 — colour/race
    
    VD3004 — highest education level attained (7 levels)
    
    VD3005 — years of schooling
    
    VD4001 — in labour force (14+)
    
    VD4002 — employed / unemployed
    
    V4013 — industry of main job, CNAE-Domiciliar 2.0, 5-digit (your bovine perimeter)
    
    V4010 — occupation of main job, COD 4-digit
    
    VD4009 — position in main job with carteira detail (employee with/without carteira, domestic, public, military, employer, self-employed, unpaid)
    
    VD4012 — contributes to social security
    
    V4019 — business registered with CNPJ (employers and self-employed)
    
    V4018 — size of employer’s business, in bands (check availability)
    
    V4039 — hours usually worked per week, main job
    
    VD4035 — hours effectively worked, all jobs
    
    VD4016 — usual monthly earnings, main job
    
    VD4017 — effective monthly earnings, main job
    
    VD4019 — usual monthly earnings, all jobs
    
    VD4010 — industry group of main job (12 groups, for sector comparisons)
    
    VD4011 — occupation group of main job
    ****
    The other database we are going to use comes from the Food and Agriculture Organisation (FAO), a branch of the United Nations. It describes the quantity of beef produced in each country. This database is in a more traditional format: a CSV file covering the years 1961 to 2024, which we will use to calculate descriptive statistics.
    It is important to emphasise that this is a technical Python project, not an econometric analysis. We use an interesting question to demonstrate the skills we have developed, and several econometric flaws were intentionally addressed in the work.
