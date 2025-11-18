import pandas as pd
import re
import pdfplumber


# These lines show up repeatedly and are easily explained away
junkLines=['LU# Arrest Number True Name PDID/CCN',
           'CuJ- offbv',
           'Arrest Date/Time',
           'LU# Arrest Number True Name PDID/CCN',
           'ProsecutorType Internal Use Only Court Date Name____________ Description____________________________ Arresting Officer DV',
           'ProsecutorType Internal Use Only Court Date Name Description Arresting Officer DV']



allPages=''
files=['/home/joe/Downloads/20251110110522.pdf',"/home/joe/Downloads/20251110090148.pdf"]
results=[]

# For all files in the above list
for f in files:

    with pdfplumber.open(f) as pdf:
        for i in range(len(pdf.pages)):
            allPages+= str(pdf.pages[i].extract_text())+'\n'
            # add each page with a '\n'
    # Replace the junk lines iwth nothing on all pages
    allPages=re.sub('|'.join(junkLines),'',allPages)

    # Each individual entry starts with a new line, then 1-3 numbers and then a bunch of stuff '.+'
    # and looks ahead till the next pattern as above(or the end of a string. The re.DOTALL will 
    # preserve line breaks as part of the string)
    lines=re.finditer('\n\d{1,3}\s.+?(?=\n\d{1,3}\s|$)',allPages,re.DOTALL)

    # Create a list of LOs as a single line
    for l in lines: 
        results.append(l.group(0))

    # # If you wanna see the results. I just left in the checks
    # for i in results:
    #     print(i)
    #     print(8*'___')


# These should be figure outable below. This one is pretty direct
LUline=r'(\d*)\s+(\d{2}/\d{2}/\d{4})\s*(\d*)\s*(\D*),\s*(\D*)(\d*)'

# The lookaheads here account for situations where there is no value
ageRaceLine=r'\d*\s*([A-za-z ,]*?)(?=Black|White|Male|Female)\s*([A-Za-z -]*?(?=Female|Male)).*(Female|Male)'

# This is obvious from the charges lines but thinking about auto-filling forms, I pulled it out
chargingAgencyLine=r'(.+)\s\d{2}/\d{2}/\d{4}\s+.'

# All charges lines start this way
chargesStart=r'OAG|USAO|Both USAO/OAG\s'

# It seems like it is always the all caps name but this needs a bit of work
assignedLine=r'Assigned To:\s*([A-Z ,]*)'

exportData=[]

for i in results:
    charges=[]
    for j in i.split('\n'):
        if re.match(LUline,j):
            capGroups=re.search(LUline,j)
            LUnumber,arrestDate,arrestTime,lastName,firstName,age=capGroups.group(1,2,3,4,5,6)
        elif re.match(ageRaceLine,j):
            capGroups=re.search(ageRaceLine,j)
            name2=capGroups.group(1)
            race=capGroups.group(2)
            gender=capGroups.group(3)
        elif re.match(chargingAgencyLine,j):
            chargingAgency=re.search(chargingAgencyLine,j).groups(1)
        elif re.match(chargesStart,j):
            charges.append(j)
        elif re.match(assignedLine,j):
            assignedAttorney=re.search(assignedLine,j).group(1)
    exportData.append({'LUnumber':LUnumber,
                        'arrestDate': arrestDate,
                      'arrestTime':arrestTime,
                      'lastName':lastName,
                      'firstName':firstName,
                      'name2':name2,
                      'age':age,
                      'race':race,
                      'gender':gender,
                      'chargingAgency':chargingAgency,
                      'charges':charges,
                      'assignedAttorney':assignedAttorney})
    

pd.json_normalize(exportData).to_csv('test.csv')
pd.json_normalize(exportData).to_json('test.json',orient='records')

