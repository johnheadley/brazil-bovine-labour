# Cell 1: Path and Settings
import time # We impote time to be able to check how much time things take to run to test the best methodology between Numpy and Pandas
import numpy as np # We import Numpy because one of the methodology is going to rely on it
import pandas as pd # We import pandas because one of the methodology is going to rely on it

# We importe the things that we need and then we define all the path for this computer to be able to access
#all the documentation that is needed
PROJECT_PATH = "/Users/johnheadley/Desktop/Polytechnique/DEPP_Year_1/Lectures/introduction_python/Project"
RAW_DATA_PATH = PROJECT_PATH + "/data/raw_data"
LAYOUT_FILE = RAW_DATA_PATH + "/code_book_pnadc/Dicionario_e_input_20221031/input_PNADC_trimestral.txt"
PNADC_FOLDER = RAW_DATA_PATH + "/data:pnadc/data_2"
#PROJECT PATH = this is are master path to be able to do less change if we need to change the documentation from place to place and for are code not to break in this case
#RAW_DATA_PATH, LAYOUT_FILE, PNADC_FOLDER, We creat sub path that are all dependant on the main one and this will be helpful because if we change the location of the main document we can still have all the code and change less things
#These path are all in CAPITAL letter in respect to the convention to say that these are elements that we set once and that we will not change

#LAYOUT_FILE This is the access to the documentation that relates the code names to the interpretation
#PNADC_FOLDER This is the acess to the txt documentation of the PNADC
#

#we Define the varibles that we have in the PNACD documentation
MIN_AGE = 15
#We define a minimum age of 15 so that PNADC (work questions from age 14) and IPUMS (work questions from age 10) cover the same population
VARIABLES = ("Ano", "Trimestre", "UF", "V1028", "V2007", "V2009", "V2010",
             "VD3004", "VD3005", "VD4001", "VD4002", "V4010", "V4013",
             "V4012", "VD4009", "V4029", "V4032", "VD4012", "V4018", "V4019",
             "V4039", "VD4035", "VD4016", "VD4017", "VD4019", "VD4010", "VD4011")
# We define the variables of interest that we have, we have 27 of them out of the 420 that there is, we do not keep all of them for the memory reason and to be able to run the code faster this liste of variable never changes so it is defined as a tuple

# Cell 2: Read the layout
#We creat a function to have all the work about the layout that is center in one function that we have to keep test and imporve to not have loss code
def read_layout(layout_path): #We use the function layout path as a parameter thid function will receive all the path instead of reading the global layout
    """Return {variable: (start, end)} from IBGE's SAS input file."""
    layout = {} #We define the dictionary that we are going to complete, I choose to use a dictionary because it will be more pratical to use keys and i can still store liste inside of it if i need to
    with open(layout_path, encoding="latin-1") as layout_file: #With as openes the document and close it automatically even if there is an errore in the code otherwise we should have added a layout close We add the encoding in the latin-1 because there is some portuguess acent in the datafile since it comes from brasil
        for line in layout_file: #This opens the document and reads it line by line  and give us one line per loop terme, the layout file is small (23 KB) so any method would work here, but we keep the same habit as for the 2 GB data files, where read() or readlines() would load everything in memory; the Windows line ending \r\n is turned into \n automatically in text mode and split() removes it, so no strip() is needed
            if not line.startswith("@"):        # keep only lines like "@0158 V4013 $5."
                continue # we use continue to skip the lines that do NOT start with @ because they are comments and SAS commandes, we could also use if start with @ it would also work but this version is simpler so we dont make the code longer for nothing
            parts = line.split()                # ['@0158', 'V4013', '$5.', ...] turns the line that are originaly written in "@0158 V4013 $5. /* Atividade no trab. principal */" into ['@0158', 'V4013', '$5.', '/*', 'Atividade', 'no', ...]. There is no argument in the split because becasue if we wrote split(" ") it would cut evrytime there is a space and the database uses some space to align collums.
            start = int(parts[0][1:]) - 1       # IBGE counts from 1, Python from 0 #This part read from inside out, in three steps string slicing drop the first carathere of the thing that do not intrest use second step int() ignores leading zeros and then we modifie because the IBGE start to count from 1 and python starts to count from zero
            width = int(parts[2].strip("$").split(".")[0]) # This read left to right remove the $ sign and does nothing if there is none and then the split. turns it into ["5", ""] and then the [0] keeps "5" and int() turns it into 5 we did not use replace because if there is decimal then it would remove it and a 8.2 would turn into 82
            layout[parts[1]] = (start,start + width) #the part[1] is the variable names that we are using as a dict key, the values are a tuple with (start,end) the reason it is a tupple is because it get them fixed and they should not change and we store end because later we can write line[start:end]
    return layout # sends us the finished dict back to the called function

layout = read_layout(LAYOUT_FILE) # it calles are result and stores it
print(len(layout), "variables | age is at", layout["V2009"]) # we then print it to check that we get 420 variables (the number in the IBGE dictionary) and that age is at (103, 106), which matches @0104 V2009 3. in the layout file

# Cell 3: Numpy methodology hand written reader, more manual way to do it
def to_number(text):
    """Turn a slice of the line into a number; blank means 'not asked' -> NaN."""
    text = text.strip()
    if text == "":
        return np.nan
    return float(text)
#We separate this methodology in multiple functions because of the size of the data base we do the modifcation once and then we run it
# text.strip() removes the spaces around the varibles and because in the database if a value was not asked it is just some space and after a strip it will become ""
#if text == "": return np.nan we define the fact that a question not asked is "" and we mark it as not a number witch is the numpy stadard for missing values and we do not use 0 or -1 or 999 because this would brake any numerical calculation that we could do
#return float(text) we transforme everything to a float because the np.nan is only possible as a float and because we have varible that could have decimal numbers like weight

def read_pnadc_numpy(data_path, layout, variables, min_age=MIN_AGE):
    """Read one PNADC file line by line and return {variable: numpy array}."""
    columns = {}
    for var in variables:
        columns[var] = []

    age_start, age_end = layout["V2009"]
    with open(data_path, encoding="latin-1") as data_file:
        for line in data_file:
            if int(line[age_start:age_end]) < min_age:
                continue
            for var in variables:
                start, end = layout[var]
                columns[var].append(to_number(line[start:end]))

    for var in variables:
        columns[var] = np.array(columns[var])
    return columns
    #def read_pnadc_numpy(data_path, layout, variables, min_age=MIN_AGE): Here we defnie the parameter on witch the function will depend and we just change the path to change the year to witch it is affacted, then we have the default argument that is the minimum of age it is 15
    #columns = {} for var in variables: columns[var] = [] Here we creat an empty liste for each of are variables we decide to not organise it by people because we are not goign to do DID au causal inference so we are going to use only on variable at the time, we do it as a liste because if we use an array it as a fixe number of elements inside so cerating a new array will require to copy evrything and this is slow so liste append will be faster and more efficient
    #age_start, age_end = layout["V2009"] Here we unpack are tuple and we do it outside the loop because it is the same possition for everyline so it we look it up everytime it is goign to be a big waste of time
    #with open(data_path, encoding="latin-1") as data_file: for line in data_file: This is the same resoning then in cell 2 it is ti close the file automatically and for each line to arrive one at the time it is essential if we want to run a big database like this
    #if int(line[age_start:age_end]) < min_age: continue this reads the age and we use continue to be able to skip everyone that is under the age of 15 and this is nit int to number because the age is never missing in are data base so we do not have to care about the NaN case
    #for var in variables: start, end = layout[var] start, end = layout[var] columns[var].append(to_number(line[start:end])) For each of are variable it finds it possition and cut it in slice and convert it and it add it in are varible liste this is probably the biggest part of the work
    #for var in variables: columns[var] = np.array(columns[var]) return columns When all the line are read each liste that we have define becomes an array and the funcrtion returns a finished dictianory of 27 array witch is the number of variable that we are intrested in that also takes out the old liste reference and so the memory of python is free

# Cell 4: Run on 2025 and compare with the IBGE data (NumPy)
file_2025 = PNADC_FOLDER + "/PNADC_032025.txt" #We use the path that we have set up in the first cell, we created the path as a variable so that we are able to change it in case we want to try to test for other years.

start_time = time.time() #This give use the current time in seconds it come from what we did in the lecture 5 and it enable to evaluate the optimisation of the code and to compare the Numpy methode and the Pandas methode
pnadc_np = read_pnadc_numpy(file_2025, layout, VARIABLES) #This calls the cell 3 and the positionsof the 27 variables it call the result that are stored in the pnadc_np
print(f"numpy: {time.time() - start_time:.1f} s, {len(pnadc_np['V2009']):,} persons") # We calculate the time it took to execute the commande before to show if it is fast enought so we substract the time we have at the end from the time we have at the end and we check how many people there is left in the dataset

weights = pnadc_np["V1028"] # this takes out the weight column to be able to do the calculation below
employed = pnadc_np["VD4002"] == 1
unemployed = pnadc_np["VD4002"] == 2
labour_force = pnadc_np["VD4001"] == 1
#These are the three bolean mask that we use to be able ti check the employement and unemployment of people and if they are or not in the labour force
print(f"Population 15+   : {weights.sum() / 1e6:.1f} million")                                  # ~171.5 This is the sum of all weights, the number of brazilan that are older than 15 year old and we have the 1e6 that is the millions
print(f"Employed         : {weights[employed].sum() / 1e6:.1f} million")                        # ~102.3 This keeps only the weights of employed people and it sums it
print(f"Unemployment rate: {weights[unemployed].sum() / weights[labour_force].sum():.1%}")      # ~5.6 % We callculate the same ILO/IBGE definition of unemployemnt rate we use the weighted number that we created to otain this variable, we also multiple by 100 to get it in percentage

# Cell 5: Save and load functions
for year in range(2012, 2026):
    pnadc_year = read_pnadc_numpy(PNADC_FOLDER + f"/PNADC_03{year}.txt", layout, VARIABLES)
    np.savez_compressed(PROJECT_PATH + f"/data/clean_data/numpy/pnadc_Q3_{year}.npz", **pnadc_year)
    print(year, "saved")
 #This saves all the documentation and the files
