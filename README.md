# PAC-Dashboard Description
A Python app to help combine BraveAI and EMIS data to save some admin time. This removes patients already seen by PAC teams or under MDT as well as remove carehome patients and those that have recent left (compensating for the data lag in Brave). It also adds eFI2 Moderate and Severe flags to the patients (these are calculated scores and still need clinical validation)

# PAC Dashboard Specs

Desktop application for generating PAC dashboards from:

- Brave Export
- Moderate eFI searches
- Severe eFI searches
- Exclusion lists

Built using:

- Python
- PyQt6
- Pandas
- OpenPyXL

## Features

- Practice file configuration
- Rule builder
- Rule set/cohort selection builder
- Dashboard generation (exports to excel)
- Import/export rule sets
- Settings stored in AppData


## How to use
Download Emis templates if needed (available in app)
Import them in to emis and run them
export the files as excel files and ensure the options for override hidden and exclude headers are ticked
link up the exported files in app to the relvent practices.
select your cohort rules
generate the dashboard.
