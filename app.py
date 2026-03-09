from flask import Flask, render_template, request, jsonify, session
import sqlite3, hashlib, os

app = Flask(__name__)
app.secret_key = os.urandom(24)
DB_PATH = "career.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    conn.commit(); conn.close()

def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

def cb(domain):
    """Clearbit logo URL helper"""
    return f"https://logo.clearbit.com/{domain}"

# ── 300+ Job Dataset ─────────────────────────────────────────────────────────
JOB_DATASET = [

    # ── IT & Software (30 jobs) ───────────────────────────────────────────────
    {"role":"Software Engineer","company":"Google","logo":cb("google.com"),"domain":"google.com","skills":["Programming","Data Structures","Algorithms","Problem Solving","System Design","Python"],"salary_min":18,"salary_max":45,"website":"https://careers.google.com"},
    {"role":"Frontend Developer","company":"Microsoft","logo":cb("microsoft.com"),"domain":"microsoft.com","skills":["Web Development","JavaScript","React","CSS","TypeScript","UI/UX Design"],"salary_min":15,"salary_max":40,"website":"https://careers.microsoft.com"},
    {"role":"Full Stack Developer","company":"Meta","logo":cb("meta.com"),"domain":"meta.com","skills":["Web Development","React","Node.js","Database","API Design","JavaScript"],"salary_min":18,"salary_max":48,"website":"https://www.metacareers.com"},
    {"role":"AI Engineer","company":"Amazon","logo":cb("amazon.com"),"domain":"amazon.com","skills":["Artificial Intelligence","Machine Learning","Python","Deep Learning","Data Science","NLP"],"salary_min":20,"salary_max":50,"website":"https://amazon.jobs"},
    {"role":"Machine Learning Engineer","company":"Netflix","logo":cb("netflix.com"),"domain":"netflix.com","skills":["Machine Learning","Python","Deep Learning","TensorFlow","Data Science","Algorithms"],"salary_min":20,"salary_max":50,"website":"https://jobs.netflix.com"},
    {"role":"Data Scientist","company":"IBM","logo":cb("ibm.com"),"domain":"ibm.com","skills":["Data Science","Machine Learning","Statistics","Python","Data Analysis","R"],"salary_min":12,"salary_max":35,"website":"https://careers.ibm.com"},
    {"role":"Cloud Engineer","company":"Google","logo":cb("google.com"),"domain":"google.com","skills":["Cloud Computing","DevOps","AWS","GCP","Kubernetes","Networking"],"salary_min":16,"salary_max":42,"website":"https://cloud.google.com/careers"},
    {"role":"DevOps Engineer","company":"Adobe","logo":cb("adobe.com"),"domain":"adobe.com","skills":["DevOps","Docker","Kubernetes","CI/CD","Automation","Cloud Computing"],"salary_min":12,"salary_max":32,"website":"https://careers.adobe.com"},
    {"role":"Cyber Security Analyst","company":"Accenture","logo":cb("accenture.com"),"domain":"accenture.com","skills":["Cyber Security","Network Security","Ethical Hacking","Risk Analysis","Compliance","SIEM"],"salary_min":10,"salary_max":30,"website":"https://www.accenture.com/careers"},
    {"role":"Mobile App Developer","company":"Apple","logo":cb("apple.com"),"domain":"apple.com","skills":["Mobile App Development","Swift","iOS","Kotlin","Programming","UI/UX Design"],"salary_min":15,"salary_max":42,"website":"https://jobs.apple.com"},
    {"role":"Backend Engineer","company":"Oracle","logo":cb("oracle.com"),"domain":"oracle.com","skills":["Programming","Database","API Design","Java","System Design","Microservices"],"salary_min":14,"salary_max":38,"website":"https://www.oracle.com/careers"},
    {"role":"Network Engineer","company":"Cisco","logo":cb("cisco.com"),"domain":"cisco.com","skills":["Networking","Network Security","Cloud Computing","Routing","Switching"],"salary_min":10,"salary_max":30,"website":"https://jobs.cisco.com"},
    {"role":"Data Engineer","company":"Flipkart","logo":cb("flipkart.com"),"domain":"flipkart.com","skills":["Data Science","Python","Database","Big Data","ETL","Cloud Computing"],"salary_min":12,"salary_max":35,"website":"https://www.flipkartcareers.com"},
    {"role":"Software Developer","company":"TCS","logo":cb("tcs.com"),"domain":"tcs.com","skills":["Programming","Software Development","Java","Testing","Database","Agile Methodology"],"salary_min":6,"salary_max":20,"website":"https://www.tcs.com/careers"},
    {"role":"System Analyst","company":"Infosys","logo":cb("infosys.com"),"domain":"infosys.com","skills":["System Design","Programming","Data Analysis","Database","Problem Solving","Documentation"],"salary_min":7,"salary_max":22,"website":"https://www.infosys.com/careers"},
    {"role":"QA Engineer","company":"Wipro","logo":cb("wipro.com"),"domain":"wipro.com","skills":["Testing","Automation Testing","Quality Assurance","Selenium","Agile Methodology"],"salary_min":5,"salary_max":18,"website":"https://careers.wipro.com"},
    {"role":"IT Consultant","company":"Cognizant","logo":cb("cognizant.com"),"domain":"cognizant.com","skills":["Cloud Computing","System Design","Project Management","Business Analysis","IT Support"],"salary_min":8,"salary_max":25,"website":"https://careers.cognizant.com"},
    {"role":"Blockchain Developer","company":"Capgemini","logo":cb("capgemini.com"),"domain":"capgemini.com","skills":["Blockchain","Programming","Cryptography","FinTech"],"salary_min":12,"salary_max":35,"website":"https://www.capgemini.com/careers"},
    {"role":"Site Reliability Engineer","company":"Atlassian","logo":cb("atlassian.com"),"domain":"atlassian.com","skills":["DevOps","Cloud Computing","Monitoring","Linux","Python","Automation"],"salary_min":15,"salary_max":40,"website":"https://www.atlassian.com/company/careers"},
    {"role":"Data Analyst","company":"Swiggy","logo":cb("swiggy.com"),"domain":"swiggy.com","skills":["Data Analytics","Python","SQL","Tableau","Statistics","Data Analysis"],"salary_min":8,"salary_max":22,"website":"https://careers.swiggy.com"},
    {"role":"Android Developer","company":"Paytm","logo":cb("paytm.com"),"domain":"paytm.com","skills":["Android","Mobile App Development","Kotlin","Firebase","Java","REST API"],"salary_min":8,"salary_max":28,"website":"https://paytm.com/careers"},
    {"role":"iOS Developer","company":"Zomato","logo":cb("zomato.com"),"domain":"zomato.com","skills":["iOS","Swift","Mobile App Development","API Design","Firebase"],"salary_min":10,"salary_max":30,"website":"https://www.zomato.com/careers"},
    {"role":"Embedded Systems Engineer","company":"Bosch","logo":cb("bosch.com"),"domain":"bosch.com","skills":["Embedded Systems","C Programming","Microcontrollers","Electronics","RTOS","PCB Design"],"salary_min":8,"salary_max":28,"website":"https://www.bosch.com/careers"},
    {"role":"Big Data Engineer","company":"HCL Technologies","logo":cb("hcltech.com"),"domain":"hcltech.com","skills":["Big Data","Hadoop","Spark","Python","Data Engineering","SQL"],"salary_min":10,"salary_max":30,"website":"https://www.hcltech.com/careers"},
    {"role":"NLP Engineer","company":"Samsung","logo":cb("samsung.com"),"domain":"samsung.com","skills":["Natural Language Processing","Python","Deep Learning","Machine Learning","BERT","Text Mining"],"salary_min":15,"salary_max":40,"website":"https://careers.samsung.com"},
    {"role":"Computer Vision Engineer","company":"Qualcomm","logo":cb("qualcomm.com"),"domain":"qualcomm.com","skills":["Computer Vision","Python","Deep Learning","Machine Learning","TensorFlow"],"salary_min":18,"salary_max":45,"website":"https://www.qualcomm.com/company/careers"},
    {"role":"IT Support Engineer","company":"Lenovo","logo":cb("lenovo.com"),"domain":"lenovo.com","skills":["IT Support","Networking","Windows Server","Linux","System Administration"],"salary_min":4,"salary_max":14,"website":"https://jobs.lenovo.com"},
    {"role":"Cybersecurity Consultant","company":"PwC","logo":cb("pwc.com"),"domain":"pwc.com","skills":["Cyber Security","Risk Analysis","Compliance","Penetration Testing","Incident Response"],"salary_min":12,"salary_max":38,"website":"https://www.pwc.com/gx/en/careers"},
    {"role":"Solutions Architect","company":"AWS","logo":cb("aws.amazon.com"),"domain":"aws.amazon.com","skills":["Cloud Computing","AWS","System Design","Microservices","DevOps","Serverless"],"salary_min":20,"salary_max":55,"website":"https://aws.amazon.com/careers"},
    {"role":"Product Engineer","company":"Razorpay","logo":cb("razorpay.com"),"domain":"razorpay.com","skills":["Programming","FinTech","API Design","System Design","Web Development","Python"],"salary_min":14,"salary_max":38,"website":"https://razorpay.com/jobs"},

    # ── Engineering (25 jobs) ─────────────────────────────────────────────────
    {"role":"Robotics Engineer","company":"Tesla","logo":cb("tesla.com"),"domain":"tesla.com","skills":["Robotics","Mechatronics","Programming","Mechanical Engineering","Control Systems"],"salary_min":15,"salary_max":45,"website":"https://www.tesla.com/careers"},
    {"role":"Mechanical Engineer","company":"Tata Motors","logo":cb("tatamotors.com"),"domain":"tatamotors.com","skills":["Mechanical Engineering","CAD","Manufacturing","Thermodynamics","Product Design","AutoCAD"],"salary_min":6,"salary_max":22,"website":"https://careers.tatamotors.com"},
    {"role":"Civil Engineer","company":"Larsen & Toubro","logo":cb("larsentoubro.com"),"domain":"larsentoubro.com","skills":["Civil Engineering","Structural Analysis","Project Management","AutoCAD","Construction Management"],"salary_min":5,"salary_max":20,"website":"https://www.larsentoubro.com/careers"},
    {"role":"Electrical Engineer","company":"Siemens","logo":cb("siemens.com"),"domain":"siemens.com","skills":["Electrical Engineering","Circuit Design","Power Systems","PLC Programming","Automation"],"salary_min":6,"salary_max":25,"website":"https://www.siemens.com/global/en/company/jobs.html"},
    {"role":"Aerospace Engineer","company":"ISRO","logo":cb("isro.gov.in"),"domain":"isro.gov.in","skills":["Aerospace Engineering","Fluid Mechanics","Thermodynamics","Structural Analysis","CAD","MATLAB"],"salary_min":8,"salary_max":30,"website":"https://www.isro.gov.in/Careers.html"},
    {"role":"Semiconductor Engineer","company":"Intel","logo":cb("intel.com"),"domain":"intel.com","skills":["Electronics Engineering","Circuit Design","VLSI","Embedded Systems"],"salary_min":12,"salary_max":38,"website":"https://jobs.intel.com"},
    {"role":"Structural Engineer","company":"Shapoorji Pallonji","logo":cb("shapoorji.in"),"domain":"shapoorji.com","skills":["Structural Analysis","Civil Engineering","AutoCAD","Construction Management","STAAD Pro"],"salary_min":6,"salary_max":22,"website":"https://www.shapoorji.in/careers"},
    {"role":"Automotive Engineer","company":"Mahindra","logo":cb("mahindra.com"),"domain":"mahindra.com","skills":["Mechanical Engineering","CAD","Manufacturing","Thermodynamics","Product Design"],"salary_min":6,"salary_max":24,"website":"https://careers.mahindra.com"},
    {"role":"Mechatronics Engineer","company":"ABB","logo":cb("abb.com"),"domain":"abb.com","skills":["Mechatronics","Automation","PLC Programming","Robotics","Control Systems","Embedded Systems"],"salary_min":8,"salary_max":28,"website":"https://careers.abb.com"},
    {"role":"Process Engineer","company":"Reliance Industries","logo":cb("ril.com"),"domain":"ril.com","skills":["Process Optimization","Safety","Quality Control","Project Management"],"salary_min":8,"salary_max":28,"website":"https://careers.ril.com"},
    {"role":"VLSI Design Engineer","company":"Qualcomm","logo":cb("qualcomm.com"),"domain":"qualcomm.com","skills":["VLSI","Circuit Design","Electronics Engineering","FPGA","Signal Processing"],"salary_min":12,"salary_max":38,"website":"https://www.qualcomm.com/company/careers"},
    {"role":"Instrumentation Engineer","company":"BHEL","logo":cb("bhel.com"),"domain":"bhel.com","skills":["Control Systems","PLC Programming","Automation","Electronics Engineering"],"salary_min":6,"salary_max":20,"website":"https://www.bhel.com/careers"},
    {"role":"Marine Engineer","company":"Shipping Corporation of India","logo":cb("sci.co.in"),"domain":"sci.co.in","skills":["Mechanical Engineering","Fluid Mechanics","Navigation","Safety Management"],"salary_min":10,"salary_max":35,"website":"https://www.sci.co.in"},
    {"role":"Petroleum Engineer","company":"ONGC","logo":cb("ongcindia.com"),"domain":"ongcindia.com","skills":["Drilling","Reservoir Engineering","Data Analysis"],"salary_min":10,"salary_max":40,"website":"https://www.ongcindia.com/web/eng/careers"},
    {"role":"Nuclear Engineer","company":"BARC","logo":cb("barc.gov.in"),"domain":"barc.gov.in","skills":["Nuclear Engineering","Radiation Safety","Physics","Reactor Design","Research"],"salary_min":8,"salary_max":30,"website":"https://www.barc.gov.in/careers"},
    {"role":"Power Systems Engineer","company":"NTPC","logo":cb("ntpc.co.in"),"domain":"ntpc.co.in","skills":["Electrical Engineering","Power Systems","Grid Management","Automation","Circuit Design"],"salary_min":8,"salary_max":28,"website":"https://www.ntpc.co.in/careers"},
    {"role":"Telecommunications Engineer","company":"Airtel","logo":cb("airtel.in"),"domain":"airtel.in","skills":["Networking","Telecommunications","Wireless Systems","Signal Processing"],"salary_min":6,"salary_max":22,"website":"https://careers.airtel.in"},
    {"role":"GIS Engineer","company":"ESRI India","logo":cb("esriindia.com"),"domain":"esriindia.com","skills":["GIS","Remote Sensing","Data Analysis","Urban Planning","Environmental Science"],"salary_min":5,"salary_max":18,"website":"https://www.esriindia.com/careers"},
    {"role":"Safety Engineer","company":"GAIL","logo":cb("gail.nic.in"),"domain":"gail.co.in","skills":["Safety Management","Risk Analysis","Compliance","Environmental Engineering"],"salary_min":7,"salary_max":24,"website":"https://www.gailonline.com"},
    {"role":"R&D Engineer","company":"DRDO","logo":cb("drdo.gov.in"),"domain":"drdo.gov.in","skills":["Research","Engineering","Problem Solving","Robotics","Electronics Engineering","Defense Systems"],"salary_min":8,"salary_max":30,"website":"https://www.drdo.gov.in/careers"},
    {"role":"Drone Engineer","company":"ideaForge","logo":cb("ideaforge.in"),"domain":"ideaforge.in","skills":["Aerospace Engineering","Embedded Systems","Programming","Control Systems","Robotics","CAD"],"salary_min":8,"salary_max":25,"website":"https://www.ideaforge.in/careers"},
    {"role":"Renewable Energy Engineer","company":"Suzlon Energy","logo":cb("suzlon.com"),"domain":"suzlon.com","skills":["Electrical Engineering","Power Systems","Project Management","CAD"],"salary_min":6,"salary_max":22,"website":"https://www.suzlon.com/careers"},
    {"role":"Construction Project Manager","company":"DLF","logo":cb("dlf.in"),"domain":"dlf.in","skills":["Construction Management","Civil Engineering","Project Management","AutoCAD","Budgeting","Leadership"],"salary_min":8,"salary_max":30,"website":"https://www.dlf.in/careers"},
    {"role":"Quality Control Engineer","company":"Bajaj Auto","logo":cb("bajajauto.com"),"domain":"bajajauto.com","skills":["Quality Control","Mechanical Engineering","Six Sigma","Lean Management","Manufacturing"],"salary_min":5,"salary_max":20,"website":"https://www.bajajauto.com/careers"},
    {"role":"Welding & Fabrication Engineer","company":"SAIL","logo":cb("sail.co.in"),"domain":"sail.co.in","skills":["Mechanical Engineering","Manufacturing","Quality Control","CAD"],"salary_min":6,"salary_max":18,"website":"https://www.sail.co.in"},

    # ── Medical & Healthcare (20 jobs) ────────────────────────────────────────
    {"role":"Doctor / Physician","company":"Apollo Hospitals","logo":cb("apollohospitals.com"),"domain":"apollohospitals.com","skills":["Clinical Skills","Diagnosis","Patient Care","Anatomy","Medicine","Physiology"],"salary_min":8,"salary_max":50,"website":"https://www.apollohospitals.com/careers"},
    {"role":"Surgeon","company":"Fortis Healthcare","logo":cb("fortishealthcare.com"),"domain":"fortishealthcare.com","skills":["Surgery","Clinical Skills","Anatomy","Patient Care","Critical Care"],"salary_min":15,"salary_max":50,"website":"https://www.fortishealthcare.com/careers"},
    {"role":"Pharmacist","company":"Apollo Pharmacy","logo":cb("apollopharmacy.in"),"domain":"apollopharmacy.in","skills":["Drug Knowledge","Patient Counseling","Pharmacology","Regulatory Affairs","Drug Dispensing"],"salary_min":4,"salary_max":15,"website":"https://www.apollopharmacy.in/careers"},
    {"role":"Physiotherapist","company":"Manipal Hospitals","logo":cb("manipalhospitals.com"),"domain":"manipalhospitals.com","skills":["Physiotherapy","Rehabilitation","Anatomy","Patient Care","Exercise Therapy","Manual Therapy"],"salary_min":4,"salary_max":18,"website":"https://www.manipalhospitals.com/careers"},
    {"role":"Radiologist","company":"Max Healthcare","logo":cb("maxhealthcare.in"),"domain":"maxhealthcare.in","skills":["Radiology","Medical Imaging","Diagnosis","CT Scan","MRI","X-Ray Interpretation"],"salary_min":12,"salary_max":40,"website":"https://www.maxhealthcare.in/careers"},
    {"role":"Biomedical Scientist","company":"Pfizer","logo":cb("pfizer.com"),"domain":"pfizer.com","skills":["Biomedical Science","Research","Laboratory Techniques","Data Analysis","Molecular Biology","Genetics"],"salary_min":8,"salary_max":30,"website":"https://www.pfizer.com/about/careers"},
    {"role":"Public Health Officer","company":"WHO","logo":cb("who.int"),"domain":"who.int","skills":["Public Health","Epidemiology","Health Policy","Community Health","Research","Biostatistics"],"salary_min":8,"salary_max":28,"website":"https://www.who.int/careers"},
    {"role":"Dentist","company":"Clove Dental","logo":cb("clovedental.in"),"domain":"clovedental.in","skills":["Dentistry","Dental Procedures","Patient Care","Anatomy","Oral Surgery","Orthodontics"],"salary_min":5,"salary_max":25,"website":"https://www.clovedental.in/careers"},
    {"role":"Staff Nurse","company":"Narayana Health","logo":cb("narayanahealth.org"),"domain":"narayanahealth.org","skills":["Nursing","Patient Care","Clinical Skills","Medication Management","Emergency Care","Wound Care"],"salary_min":3,"salary_max":12,"website":"https://careers.narayanahealth.org"},
    {"role":"Lab Technician","company":"Dr Lal PathLabs","logo":cb("lalpathlabs.com"),"domain":"lalpathlabs.com","skills":["Medical Laboratory Technology","Lab Techniques","Diagnostic Testing","Sample Analysis","Quality Control"],"salary_min":3,"salary_max":12,"website":"https://www.lalpathlabs.com/careers"},
    {"role":"Psychiatrist","company":"NIMHANS","logo":cb("nimhans.ac.in"),"domain":"nimhans.ac.in","skills":["Psychiatry","Mental Health","Diagnosis","Patient Care","Pharmacology","CBT"],"salary_min":10,"salary_max":40,"website":"https://nimhans.ac.in"},
    {"role":"Epidemiologist","company":"ICMR","logo":cb("icmr.gov.in"),"domain":"icmr.gov.in","skills":["Epidemiology","Public Health","Research","Biostatistics","Data Analysis","Health Policy"],"salary_min":8,"salary_max":25,"website":"https://www.icmr.gov.in"},
    {"role":"Clinical Research Associate","company":"Novartis","logo":cb("novartis.com"),"domain":"novartis.com","skills":["Biomedical Science","Research","Regulatory Affairs","Data Analysis","Documentation"],"salary_min":6,"salary_max":22,"website":"https://www.novartis.com/careers"},
    {"role":"Occupational Therapist","company":"Medanta","logo":cb("medanta.org"),"domain":"medanta.org","skills":["Occupational Therapy","Rehabilitation","Patient Care","Anatomy","Therapeutic Activities"],"salary_min":4,"salary_max":16,"website":"https://www.medanta.org/careers"},
    {"role":"Forensic Medical Officer","company":"AIIMS","logo":cb("aiims.edu"),"domain":"aiims.edu","skills":["Clinical Skills","Anatomy","Toxicology","Documentation","Medical Examination"],"salary_min":8,"salary_max":30,"website":"https://www.aiims.edu"},
    {"role":"Dietitian / Nutritionist","company":"Aster Hospitals","logo":cb("asterhospitals.in"),"domain":"asterhospitals.in","skills":["Nutrition","Patient Care","Dietetics","Clinical Skills","Communication","Sports Nutrition"],"salary_min":4,"salary_max":15,"website":"https://www.asterhospitals.in/careers"},
    {"role":"Cardiologist","company":"Hinduja Hospital","logo":cb("hindujahospital.com"),"domain":"hindujahospital.com","skills":["Clinical Skills","Diagnosis","Patient Care","Medicine","Anatomy"],"salary_min":20,"salary_max":60,"website":"https://www.hindujahospital.com/careers"},
    {"role":"Pediatrician","company":"Rainbow Hospitals","logo":cb("rainbowhospitals.in"),"domain":"rainbowhospitals.in","skills":["Clinical Skills","Patient Care","Diagnosis","Anatomy","Medicine"],"salary_min":10,"salary_max":40,"website":"https://www.rainbowhospitals.in/careers"},
    {"role":"Health Informatics Specialist","company":"Practo","logo":cb("practo.com"),"domain":"practo.com","skills":["Healthcare","Data Analysis","IT Support","Database","Health Policy","Programming"],"salary_min":8,"salary_max":25,"website":"https://careers.practo.com"},
    {"role":"Medical Lab Scientist","company":"Thyrocare","logo":cb("thyrocare.com"),"domain":"thyrocare.com","skills":["Medical Laboratory Technology","Hematology","Biochemistry","Quality Control","Lab Techniques"],"salary_min":4,"salary_max":15,"website":"https://www.thyrocare.com/careers"},

    # ── Arts & Science (15 jobs) ──────────────────────────────────────────────
    {"role":"Research Scientist","company":"CSIR","logo":cb("csir.res.in"),"domain":"csir.res.in","skills":["Research","Lab Techniques","Data Analysis","Statistics"],"salary_min":5,"salary_max":20,"website":"https://www.csir.res.in"},
    {"role":"Mathematician / Statistician","company":"RBI","logo":cb("rbi.org.in"),"domain":"rbi.org.in","skills":["B.Sc Mathematics","Statistical Analysis","Data Modeling","Probability","Quantitative Methods"],"salary_min":6,"salary_max":22,"website":"https://www.rbi.org.in/Scripts/Opportunities.aspx"},
    {"role":"Chemist","company":"UPL Limited","logo":cb("upl-ltd.com"),"domain":"upl-ltd.com","skills":["B.Sc Chemistry","Lab Techniques","Organic Chemistry","Chemical Analysis","Safety","Research"],"salary_min":5,"salary_max":18,"website":"https://www.upl-ltd.com/careers"},
    {"role":"Content Writer","company":"Times of India","logo":cb("timesofindia.com"),"domain":"timesofindia.com","skills":["Writing","Communication","Research","Editing","Content Writing"],"salary_min":3,"salary_max":12,"website":"https://careers.timesgroup.com"},
    {"role":"Sociologist","company":"UNDP India","logo":cb("undp.org"),"domain":"undp.org","skills":["B.A Sociology","Social Research","Policy Analysis","Communication","Data Collection","Critical Thinking"],"salary_min":5,"salary_max":18,"website":"https://jobs.undp.org"},
    {"role":"Political Analyst","company":"Observer Research Foundation","logo":cb("orfonline.org"),"domain":"orfonline.org","skills":["B.A Political Science","Policy Analysis","Research","International Relations","Writing"],"salary_min":4,"salary_max":18,"website":"https://www.orfonline.org/careers"},
    {"role":"Actuary","company":"LIC of India","logo":cb("licindia.in"),"domain":"licindia.in","skills":["Actuarial Science","B.Sc Mathematics","Statistics","Financial Mathematics","Risk Management","Probability"],"salary_min":8,"salary_max":35,"website":"https://licindia.in"},
    {"role":"Wildlife Biologist","company":"WWF India","logo":cb("wwfindia.org"),"domain":"wwfindia.org","skills":["Wildlife Biology","B.Sc Zoology","Ecology","Field Research","Conservation","GIS","Data Analysis"],"salary_min":4,"salary_max":16,"website":"https://www.wwfindia.org/about_wwf/jobs"},
    {"role":"Botanist","company":"Botanical Survey of India","logo":cb("bsi.gov.in"),"domain":"bsi.gov.in","skills":["B.Sc Botany","Plant Biology","Taxonomy","Ecology","Field Work","Research"],"salary_min":4,"salary_max":15,"website":"https://www.bsi.gov.in"},
    {"role":"Astrophysicist","company":"IIA Bengaluru","logo":cb("iiap.res.in"),"domain":"iiap.res.in","skills":["B.Sc Physics","Quantum Mechanics","Mathematical Physics","Research","MATLAB"],"salary_min":6,"salary_max":22,"website":"https://www.iiap.res.in/careers"},
    {"role":"Psychometrist","company":"Mettl","logo":cb("mettl.com"),"domain":"mettl.com","skills":["B.Sc Psychology","Assessment","Behavioral Analysis","Research","Statistics","Communication"],"salary_min":4,"salary_max":15,"website":"https://mettl.com/careers"},
    {"role":"Forensic Scientist","company":"Central Forensic Science Laboratory","logo":cb("mha.gov.in"),"domain":"mha.gov.in","skills":["B.Sc Chemistry","Lab Techniques","Data Analysis","Documentation","Research"],"salary_min":5,"salary_max":18,"website":"https://www.mha.gov.in"},
    {"role":"Data Journalist","company":"Hindustan Times","logo":cb("hindustantimes.com"),"domain":"hindustantimes.com","skills":["B.Sc Statistics","Data Analysis","Journalism","Writing","Visualization","Communication"],"salary_min":4,"salary_max":16,"website":"https://careers.hindustantimes.com"},
    {"role":"Epidemiology Researcher","company":"AIPH","logo":cb("aiph.edu.in"),"domain":"aiph.edu.in","skills":["Public Health","B.Sc Statistics","Epidemiology","Research","Biostatistics","Data Analysis"],"salary_min":5,"salary_max":18,"website":"https://aiph.edu.in"},
    {"role":"Science Communicator","company":"Science Reporter","logo":cb("csir.res.in"),"domain":"csir.res.in","skills":["Writing","Research","Communication","Content Writing","Journalism"],"salary_min":3,"salary_max":12,"website":"https://www.sciencereporter.in"},

    # ── Commerce & Business (20 jobs) ─────────────────────────────────────────
    {"role":"Financial Analyst","company":"Goldman Sachs","logo":cb("goldmansachs.com"),"domain":"goldmansachs.com","skills":["Finance","Financial Modeling","Investment Analysis","Accounting","Data Analysis","Valuation"],"salary_min":12,"salary_max":45,"website":"https://www.goldmansachs.com/careers"},
    {"role":"Investment Banker","company":"JP Morgan","logo":cb("jpmorgan.com"),"domain":"jpmorgan.com","skills":["Investment Analysis","Financial Modeling","Valuation","Deal Structuring","Finance","M&A"],"salary_min":15,"salary_max":50,"website":"https://careers.jpmorgan.com"},
    {"role":"Chartered Accountant","company":"Deloitte","logo":cb("deloitte.com"),"domain":"deloitte.com","skills":["Accounting","Auditing","Tax Planning","Financial Reporting","Compliance","GST"],"salary_min":6,"salary_max":25,"website":"https://www2.deloitte.com/careers"},
    {"role":"Business Analyst","company":"McKinsey","logo":cb("mckinsey.com"),"domain":"mckinsey.com","skills":["Business Administration","Market Analysis","Data Analysis","Strategic Planning","Consulting","Communication"],"salary_min":12,"salary_max":40,"website":"https://www.mckinsey.com/careers"},
    {"role":"Risk Manager","company":"HSBC","logo":cb("hsbc.com"),"domain":"hsbc.com","skills":["Risk Management","Finance","Compliance","Data Analysis","Banking"],"salary_min":12,"salary_max":38,"website":"https://www.hsbc.com/careers"},
    {"role":"Marketing Manager","company":"HUL","logo":cb("hul.co.in"),"domain":"hul.co.in","skills":["Marketing","Brand Strategy","Market Analysis","Digital Marketing","Campaign Management","Consumer Behavior"],"salary_min":10,"salary_max":35,"website":"https://careers.hul.co.in"},
    {"role":"SEO Specialist","company":"HubSpot","logo":cb("hubspot.com"),"domain":"hubspot.com","skills":["SEO","Digital Marketing","Content Strategy","Analytics","SEM"],"salary_min":5,"salary_max":20,"website":"https://www.hubspot.com/careers"},
    {"role":"Operations Manager","company":"Reliance Industries","logo":cb("ril.com"),"domain":"ril.com","skills":["MBA Operations","Supply Chain","Process Optimization","Leadership","Project Management","Logistics"],"salary_min":10,"salary_max":35,"website":"https://careers.ril.com"},
    {"role":"HR Manager","company":"Infosys","logo":cb("infosys.com"),"domain":"infosys.com","skills":["MBA HR","Talent Management","Recruitment","Employee Relations","Training","HR Analytics"],"salary_min":8,"salary_max":28,"website":"https://www.infosys.com/careers"},
    {"role":"Product Manager","company":"Amazon","logo":cb("amazon.com"),"domain":"amazon.com","skills":["MBA Business Analytics","Strategic Planning","Product Development","Market Analysis","Leadership","Data Analytics"],"salary_min":15,"salary_max":50,"website":"https://amazon.jobs"},
    {"role":"Supply Chain Manager","company":"Flipkart","logo":cb("flipkart.com"),"domain":"flipkart.com","skills":["Supply Chain Management","Logistics","Inventory Management","Operations Management","ERP","Vendor Management"],"salary_min":10,"salary_max":32,"website":"https://www.flipkartcareers.com"},
    {"role":"E-Commerce Manager","company":"Myntra","logo":cb("myntra.com"),"domain":"myntra.com","skills":["E-Commerce","Digital Marketing","Retail Management","Customer Experience","Marketing","Data Analysis"],"salary_min":8,"salary_max":28,"website":"https://careers.myntra.com"},
    {"role":"Entrepreneur / Founder","company":"Startup India","logo":cb("startupindia.gov.in"),"domain":"startupindia.gov.in","skills":["Entrepreneurship","Business Development","Innovation","Leadership","Financial Planning","Market Research"],"salary_min":4,"salary_max":100,"website":"https://www.startupindia.gov.in"},
    {"role":"Brand Manager","company":"ITC Limited","logo":cb("itcportal.com"),"domain":"itcportal.com","skills":["Marketing","Brand Strategy","Consumer Behavior","Market Analysis","Digital Marketing","Communication"],"salary_min":8,"salary_max":30,"website":"https://www.itcportal.com/careers"},
    {"role":"Retail Store Manager","company":"Reliance Retail","logo":cb("relianceretail.com"),"domain":"relianceretail.com","skills":["Retail Management","Customer Service","Inventory Management","Sales","Visual Merchandising"],"salary_min":6,"salary_max":20,"website":"https://careers.relianceretail.com"},
    {"role":"Corporate Finance Analyst","company":"Tata Capital","logo":cb("tatacapital.com"),"domain":"tatacapital.com","skills":["Corporate Finance","Financial Modeling","Valuation","DCF","Investment Analysis","Excel"],"salary_min":10,"salary_max":35,"website":"https://www.tatacapital.com/careers"},
    {"role":"Tax Consultant","company":"KPMG","logo":cb("kpmg.com"),"domain":"kpmg.com","skills":["Accounting","Tax Planning","Compliance","GST","Income Tax","Financial Reporting"],"salary_min":6,"salary_max":25,"website":"https://home.kpmg/careers"},
    {"role":"Management Consultant","company":"BCG","logo":cb("bcg.com"),"domain":"bcg.com","skills":["Strategic Management","Business Administration","Market Analysis","Data Analysis","Leadership","Communication"],"salary_min":15,"salary_max":50,"website":"https://careers.bcg.com"},
    {"role":"Digital Marketing Specialist","company":"Nykaa","logo":cb("nykaa.com"),"domain":"nykaa.com","skills":["Digital Marketing","SEO","Social Media","Content Marketing","Analytics","CRM"],"salary_min":5,"salary_max":20,"website":"https://careers.nykaa.com"},
    {"role":"International Trade Manager","company":"EXIM Bank","logo":cb("eximbankindia.in"),"domain":"eximbankindia.in","skills":["International Business","Trade Finance","Global Markets","Finance","Export-Import"],"salary_min":8,"salary_max":28,"website":"https://www.eximbankindia.in"},

    # ── Law (15 jobs) ─────────────────────────────────────────────────────────
    {"role":"Corporate Lawyer","company":"Deloitte Legal","logo":cb("deloitte.com"),"domain":"deloitte.com","skills":["Corporate Law","Contract Drafting","Legal Research","Compliance","Negotiation","M&A"],"salary_min":8,"salary_max":40,"website":"https://www2.deloitte.com/careers"},
    {"role":"Cyber Law Specialist","company":"EY","logo":cb("ey.com"),"domain":"ey.com","skills":["Cyber Law","IT Law","Legal Research","Compliance","Data Privacy","GDPR"],"salary_min":8,"salary_max":35,"website":"https://www.ey.com/careers"},
    {"role":"Criminal Defense Lawyer","company":"Bar Council of India","logo":cb("barcouncilofindia.org"),"domain":"barcouncilofindia.org","skills":["Criminal Law","Legal Research","Advocacy","Case Analysis","Court Procedures","Evidence Law"],"salary_min":5,"salary_max":30,"website":"https://www.barcouncilofindia.org"},
    {"role":"Environmental Lawyer","company":"WWF India","logo":cb("wwfindia.org"),"domain":"wwfindia.org","skills":["Environmental Law","Legal Research","Policy Analysis","Advocacy","Compliance","Sustainability"],"salary_min":6,"salary_max":25,"website":"https://www.wwfindia.org/about_wwf/jobs"},
    {"role":"IP Attorney","company":"LexOrbis","logo":cb("lexorbis.com"),"domain":"lexorbis.com","skills":["Intellectual Property Law","Patent Filing","Trademark","Copyright","Legal Research","IP Strategy"],"salary_min":8,"salary_max":35,"website":"https://www.lexorbis.com/careers"},
    {"role":"Human Rights Lawyer","company":"Amnesty International","logo":cb("amnesty.org"),"domain":"amnesty.org","skills":["Human Rights","International Law","Legal Research","Advocacy","Communication","Policy Analysis"],"salary_min":5,"salary_max":22,"website":"https://www.amnesty.org"},
    {"role":"Tax Lawyer","company":"Nishith Desai Associates","logo":cb("nishithdesai.com"),"domain":"nishithdesai.com","skills":["Tax Law","Corporate Law","Legal Research","Compliance","Contract Drafting"],"salary_min":8,"salary_max":40,"website":"https://www.nishithdesai.com/careers"},
    {"role":"Family Lawyer","company":"DSK Legal","logo":cb("dsklegal.com"),"domain":"dsklegal.com","skills":["Family Law","Legal Research","Mediation","Advocacy","Child Custody","Communication"],"salary_min":4,"salary_max":20,"website":"https://www.dsklegal.com"},
    {"role":"Constitutional Lawyer","company":"Supreme Court Bar Association","logo":cb("sci.nic.in"),"domain":"sci.nic.in","skills":["Constitutional Law","Legal Research","Advocacy","Judicial Process","Litigation"],"salary_min":6,"salary_max":35,"website":"https://sci.nic.in"},
    {"role":"International Trade Lawyer","company":"Cyril Amarchand Mangaldas","logo":cb("cyrilshroff.com"),"domain":"cyrilshroff.com","skills":["International Law","Corporate Law","Trade Law","Legal Research","Compliance","Negotiation"],"salary_min":10,"salary_max":45,"website":"https://www.cyrilshroff.com/careers"},
    {"role":"Compliance Officer","company":"SEBI","logo":cb("sebi.gov.in"),"domain":"sebi.gov.in","skills":["Compliance","Corporate Law","Legal Research","Regulatory Affairs","Risk Management"],"salary_min":8,"salary_max":28,"website":"https://www.sebi.gov.in"},
    {"role":"Legal Advisor","company":"Tata Sons","logo":cb("tata.com"),"domain":"tata.com","skills":["Corporate Law","Contract Drafting","Legal Research","Compliance","Negotiation","Business Law"],"salary_min":10,"salary_max":40,"website":"https://www.tata.com/careers"},
    {"role":"Public Prosecutor","company":"Ministry of Law & Justice","logo":cb("legalaffairs.gov.in"),"domain":"legalaffairs.gov.in","skills":["Criminal Law","Legal Research","Advocacy","Court Procedures","Evidence Law","Communication"],"salary_min":6,"salary_max":22,"website":"https://legalaffairs.gov.in"},
    {"role":"Labour Law Consultant","company":"AZB Partners","logo":cb("azbpartners.com"),"domain":"azbpartners.com","skills":["Corporate Law","Compliance","Legal Research","Contract Drafting","HR Analytics"],"salary_min":8,"salary_max":35,"website":"https://www.azbpartners.com/careers"},
    {"role":"Arbitration Lawyer","company":"Trilegal","logo":cb("trilegal.com"),"domain":"trilegal.com","skills":["International Law","Legal Research","Advocacy","Negotiation","Corporate Law","Compliance"],"salary_min":8,"salary_max":40,"website":"https://www.trilegal.com/careers"},

    # ── Design & Creative (15 jobs) ───────────────────────────────────────────
    {"role":"UX Designer","company":"Adobe","logo":cb("adobe.com"),"domain":"adobe.com","skills":["UI/UX Design","User Research","Prototyping","Figma","Design Thinking","Usability Testing"],"salary_min":8,"salary_max":30,"website":"https://careers.adobe.com"},
    {"role":"Graphic Designer","company":"Canva","logo":cb("canva.com"),"domain":"canva.com","skills":["Graphic Design","Illustration","Typography","Brand Design","Adobe Creative Suite","Photoshop"],"salary_min":5,"salary_max":20,"website":"https://www.canva.com/careers"},
    {"role":"Game Developer","company":"Ubisoft","logo":cb("ubisoft.com"),"domain":"ubisoft.com","skills":["Game Design","Programming","Unity","C++","3D Modeling","Game Development","Unreal Engine"],"salary_min":8,"salary_max":30,"website":"https://www.ubisoft.com/en-us/company/careers"},
    {"role":"Interior Designer","company":"Godrej Interio","logo":cb("godrej.com"),"domain":"godrej.com","skills":["Interior Design","Space Planning","3D Visualization","AutoCAD","Material Knowledge","SketchUp"],"salary_min":5,"salary_max":20,"website":"https://careers.godrej.com"},
    {"role":"Fashion Designer","company":"Fabindia","logo":cb("fabindia.com"),"domain":"fabindia.com","skills":["Fashion Design","Textile Knowledge","Pattern Making","Illustration","Brand Strategy","Trend Analysis"],"salary_min":4,"salary_max":18,"website":"https://www.fabindia.com/careers"},
    {"role":"Motion Graphics Artist","company":"Zee Entertainment","logo":cb("zee.com"),"domain":"zee.com","skills":["Motion Graphics","Animation","After Effects","3D Animation","Storytelling","Premiere Pro"],"salary_min":5,"salary_max":18,"website":"https://www.zee.com/careers"},
    {"role":"Product Designer","company":"Flipkart","logo":cb("flipkart.com"),"domain":"flipkart.com","skills":["UI/UX Design","Product Design","Figma","User Research","Prototyping","Design Thinking"],"salary_min":10,"salary_max":35,"website":"https://www.flipkartcareers.com"},
    {"role":"Brand Identity Designer","company":"Ogilvy India","logo":cb("ogilvy.com"),"domain":"ogilvy.com","skills":["Brand Design","Graphic Design","Typography","Visual Communication","Illustrator","Creative Direction"],"salary_min":6,"salary_max":22,"website":"https://www.ogilvy.com/careers"},
    {"role":"Photographer","company":"National Geographic","logo":cb("nationalgeographic.com"),"domain":"nationalgeographic.com","skills":["Photography","Camera Techniques","Lighting","Photo Editing","Photoshop","Visual Storytelling"],"salary_min":4,"salary_max":20,"website":"https://www.nationalgeographic.com/careers"},
    {"role":"Film Director","company":"Dharma Productions","logo":cb("dharmaproductions.com"),"domain":"dharmaproductions.com","skills":["Film Making","Cinematography","Storytelling","Direction","Script Writing","Editing"],"salary_min":8,"salary_max":50,"website":"https://www.dharmaproductions.com"},
    {"role":"Art Director","company":"Leo Burnett India","logo":cb("leoburnett.com"),"domain":"leoburnett.com","skills":["Graphic Design","Brand Design","Typography","Creative Direction","Advertising","Visual Communication"],"salary_min":8,"salary_max":30,"website":"https://www.leoburnett.com/careers"},
    {"role":"3D Artist / Visualizer","company":"Prana Animation Studios","logo":cb("pranastudio.com"),"domain":"pranastudio.com","skills":["3D Modeling","Rendering","Maya","Animation","Lighting","Texturing"],"salary_min":5,"salary_max":20,"website":"https://pranastudio.com/careers"},
    {"role":"Game Artist","company":"99Games","logo":cb("99games.in"),"domain":"99games.in","skills":["Game Art","3D Modeling","Character Design","Texturing","Unity","Digital Painting"],"salary_min":5,"salary_max":18,"website":"https://www.99games.in/careers"},
    {"role":"Creative Director","company":"BBDO India","logo":cb("bbdo.com"),"domain":"bbdo.com","skills":["Brand Design","Advertising","Creative Direction","Copywriting","Campaign Management","Communication"],"salary_min":15,"salary_max":50,"website":"https://www.bbdo.com/careers"},
    {"role":"Concept Artist","company":"DQ Entertainment","logo":cb("dqe.in"),"domain":"dqe.in","skills":["Concept Art","Digital Painting","Character Design","Environment Design","Photoshop","Illustration"],"salary_min":5,"salary_max":18,"website":"https://www.dqe.in/careers"},

    # ── Psychology (10 jobs) ──────────────────────────────────────────────────
    {"role":"Clinical Psychologist","company":"NIMHANS","logo":cb("nimhans.ac.in"),"domain":"nimhans.ac.in","skills":["Clinical Psychology","CBT","Mental Health","Diagnosis","Therapy Techniques","Clinical Assessment"],"salary_min":5,"salary_max":20,"website":"https://nimhans.ac.in/careers"},
    {"role":"Child Psychologist","company":"Rainbow Hospitals","logo":cb("rainbowhospitals.in"),"domain":"rainbowhospitals.in","skills":["Child Psychology","Play Therapy","Counseling","Assessment","Child Development","Behavioral Analysis"],"salary_min":5,"salary_max":20,"website":"https://www.rainbowhospitals.in/careers"},
    {"role":"Counseling Psychologist","company":"iCall TISS","logo":cb("tiss.edu"),"domain":"tiss.edu","skills":["Counseling Psychology","Active Listening","Mental Health","Group Therapy","Communication","Therapeutic Techniques"],"salary_min":4,"salary_max":16,"website":"https://www.tiss.edu/jobs"},
    {"role":"Industrial Psychologist","company":"Accenture","logo":cb("accenture.com"),"domain":"accenture.com","skills":["Industrial Psychology","Organizational Behavior","HR Analytics","Assessment","Training","Work Psychology"],"salary_min":6,"salary_max":22,"website":"https://www.accenture.com/careers"},
    {"role":"Neuropsychologist","company":"AIIMS","logo":cb("aiims.edu"),"domain":"aiims.edu","skills":["Neuropsychology","Brain Research","Neuroscience","Clinical Assessment","Data Analysis","Research"],"salary_min":8,"salary_max":30,"website":"https://www.aiims.edu"},
    {"role":"Forensic Psychologist","company":"CBI","logo":cb("cbi.gov.in"),"domain":"cbi.gov.in","skills":["Forensic Psychology","Criminal Psychology","Assessment","Behavioral Analysis","Legal Knowledge","Research"],"salary_min":6,"salary_max":22,"website":"https://www.cbi.gov.in"},
    {"role":"Behavioral Analyst","company":"Byju's","logo":cb("byjus.com"),"domain":"byjus.com","skills":["Behavioral Psychology","Research","Cognitive Techniques","Assessment","Data Analysis","Communication"],"salary_min":5,"salary_max":18,"website":"https://byjus.com/careers"},
    {"role":"School Counselor","company":"Delhi Public School","logo":cb("dpsrkp.net"),"domain":"dpsrkp.net","skills":["Counseling Psychology","Child Psychology","Mental Health","Communication","Educational Psychology","Assessment"],"salary_min":4,"salary_max":14,"website":"https://www.dpsrkp.net/careers"},
    {"role":"Mental Health Researcher","company":"ICMR","logo":cb("icmr.gov.in"),"domain":"icmr.gov.in","skills":["Mental Health Research","Research Methodology","Data Analysis","Neuroscience","Biostatistics"],"salary_min":6,"salary_max":22,"website":"https://www.icmr.gov.in"},
    {"role":"Rehabilitation Psychologist","company":"Medanta","logo":cb("medanta.org"),"domain":"medanta.org","skills":["Clinical Psychology","Rehabilitation","Patient Care","Counseling","Behavioral Analysis","CBT"],"salary_min":5,"salary_max":18,"website":"https://www.medanta.org/careers"},

    # ── Education / Teaching (12 jobs) ────────────────────────────────────────
    {"role":"Professor","company":"IIT Delhi","logo":cb("iitd.ac.in"),"domain":"iitd.ac.in","skills":["Educational Psychology","Curriculum Design","Research","Communication","Subject Expertise","M.Ed"],"salary_min":8,"salary_max":25,"website":"https://home.iitd.ac.in/jobs.php"},
    {"role":"School Teacher","company":"Cambridge International School","logo":cb("cambridgeinternational.org"),"domain":"cambridgeinternational.org","skills":["B.Ed","Curriculum Design","Classroom Management","Communication","Pedagogy","Lesson Planning"],"salary_min":4,"salary_max":15,"website":"https://www.cambridgeinternational.org"},
    {"role":"Educational Technologist","company":"BYJU'S","logo":cb("byjus.com"),"domain":"byjus.com","skills":["Educational Technology","Curriculum Design","E-Learning","Instructional Design","LMS","Video Production"],"salary_min":5,"salary_max":18,"website":"https://byjus.com/careers"},
    {"role":"Instructional Designer","company":"Coursera","logo":cb("coursera.org"),"domain":"coursera.org","skills":["Curriculum Design","Instructional Design","E-Learning","LMS","Content Development"],"salary_min":6,"salary_max":22,"website":"https://careers.coursera.org"},
    {"role":"Special Education Teacher","company":"Vidyasagar Trust","logo":cb("vidyasagartrust.org"),"domain":"vidyasagartrust.org","skills":["Special Education","Inclusive Education","Child Development","IEP Planning","Communication","Patience"],"salary_min":4,"salary_max":14,"website":"https://vidyasagartrust.org"},
    {"role":"Principal / School Head","company":"Ryan International Schools","logo":cb("ryangroup.org"),"domain":"ryangroup.org","skills":["Educational Leadership","School Management","Curriculum Development","Leadership","Policy","B.Ed"],"salary_min":8,"salary_max":25,"website":"https://www.ryangroup.org/careers"},
    {"role":"E-Learning Developer","company":"Simplilearn","logo":cb("simplilearn.com"),"domain":"simplilearn.com","skills":["Educational Technology","E-Learning Platforms","Digital Tools","LMS","Gamification"],"salary_min":5,"salary_max":18,"website":"https://www.simplilearn.com/careers"},
    {"role":"Early Childhood Educator","company":"Podar Prep","logo":cb("podar.org"),"domain":"podar.org","skills":["Early Childhood Education","Child Development","Play-Based Learning","Communication","Pedagogy","Patience"],"salary_min":3,"salary_max":12,"website":"https://www.podar.org/careers"},
    {"role":"Educational Psychologist","company":"British Council India","logo":cb("britishcouncil.in"),"domain":"britishcouncil.in","skills":["Educational Psychology","Learning Theory","Assessment","Counseling","Cognitive Development","Research"],"salary_min":5,"salary_max":20,"website":"https://www.britishcouncil.in/careers"},
    {"role":"Curriculum Designer","company":"NCERT","logo":cb("ncert.nic.in"),"domain":"ncert.nic.in","skills":["Curriculum Design","Instructional Design","Learning Objectives","Assessment Design","Content Development"],"salary_min":5,"salary_max":18,"website":"https://ncert.nic.in"},
    {"role":"Corporate Trainer","company":"Deloitte","logo":cb("deloitte.com"),"domain":"deloitte.com","skills":["Training","Communication","Curriculum Design","Leadership","MBA HR","Organizational Development"],"salary_min":6,"salary_max":22,"website":"https://www2.deloitte.com/careers"},
    {"role":"Academic Counselor","company":"Vedantu","logo":cb("vedantu.com"),"domain":"vedantu.com","skills":["Counseling Psychology","Communication","Educational Psychology","Career Counseling","Behavioral Analysis"],"salary_min":4,"salary_max":14,"website":"https://www.vedantu.com/careers"},

    # ── Management (15 jobs) ──────────────────────────────────────────────────
    {"role":"Project Manager","company":"TCS","logo":cb("tcs.com"),"domain":"tcs.com","skills":["Project Management","Agile Methodology","Stakeholder Management","Leadership","Budgeting","Risk Management"],"salary_min":12,"salary_max":40,"website":"https://www.tcs.com/careers"},
    {"role":"Strategy Consultant","company":"Bain & Company","logo":cb("bain.com"),"domain":"bain.com","skills":["Strategic Management","MBA Finance","Business Administration","Market Analysis","Financial Planning","Communication"],"salary_min":15,"salary_max":50,"website":"https://www.bain.com/careers"},
    {"role":"Operations Director","company":"Maersk India","logo":cb("maersk.com"),"domain":"maersk.com","skills":["MBA Operations","Supply Chain","Logistics","Process Optimization","Leadership","Six Sigma"],"salary_min":18,"salary_max":55,"website":"https://www.maersk.com/careers"},
    {"role":"MBA Finance Analyst","company":"ICICI Bank","logo":cb("icicibank.com"),"domain":"icicibank.com","skills":["MBA Finance","Corporate Finance","Financial Strategy","Investment Management","Risk","Valuation"],"salary_min":10,"salary_max":35,"website":"https://www.icicibank.com/aboutus/careers"},
    {"role":"Marketing Head","company":"P&G India","logo":cb("pg.com"),"domain":"pg.com","skills":["MBA Marketing","Marketing Strategy","Brand Management","Consumer Behavior","Analytics","Digital Marketing"],"salary_min":15,"salary_max":50,"website":"https://www.pg.com/en_IN/careers"},
    {"role":"HR Business Partner","company":"Wipro","logo":cb("wipro.com"),"domain":"wipro.com","skills":["MBA HR","Talent Management","HR Analytics","Organizational Development","Employee Relations","Recruitment"],"salary_min":10,"salary_max":32,"website":"https://careers.wipro.com"},
    {"role":"Business Intelligence Manager","company":"Mu Sigma","logo":cb("mu-sigma.com"),"domain":"mu-sigma.com","skills":["MBA Business Analytics","Business Intelligence","Data Analytics","Power BI","Tableau","Strategic Planning"],"salary_min":12,"salary_max":38,"website":"https://www.mu-sigma.com/careers"},
    {"role":"General Manager","company":"Marriott Hotels","logo":cb("marriott.com"),"domain":"marriott.com","skills":["Hotel Management","Operations Management","Leadership","Revenue Management","Customer Service"],"salary_min":15,"salary_max":45,"website":"https://jobs.marriott.com"},
    {"role":"Startup CEO","company":"NASSCOM StartupHub","logo":cb("nasscom.in"),"domain":"nasscom.in","skills":["Entrepreneurship","Strategic Management","Leadership","Financial Planning","Market Research","Business Development"],"salary_min":5,"salary_max":100,"website":"https://www.nasscom.in"},
    {"role":"Logistics Manager","company":"BlueDart","logo":cb("bluedart.com"),"domain":"bluedart.com","skills":["Supply Chain Management","Logistics","Inventory Management","Operations Management","ERP","Vendor Management"],"salary_min":8,"salary_max":28,"website":"https://www.bluedart.com/careers"},
    {"role":"Quality Manager (Six Sigma)","company":"Honeywell India","logo":cb("honeywell.com"),"domain":"honeywell.com","skills":["MBA Operations","Six Sigma","Quality Management","Lean Management","Process Optimization","Leadership"],"salary_min":10,"salary_max":35,"website":"https://careers.honeywell.com"},
    {"role":"Business Development Manager","company":"Salesforce India","logo":cb("salesforce.com"),"domain":"salesforce.com","skills":["Business Administration","Strategic Planning","Negotiation","Communication","CRM","Market Analysis"],"salary_min":10,"salary_max":35,"website":"https://salesforce.com/careers"},
    {"role":"CXO Executive","company":"Wipro","logo":cb("wipro.com"),"domain":"wipro.com","skills":["Strategic Management","Leadership","Financial Planning","Operations Management","MBA Finance","Communication"],"salary_min":30,"salary_max":100,"website":"https://careers.wipro.com"},
    {"role":"Program Manager","company":"Microsoft India","logo":cb("microsoft.com"),"domain":"microsoft.com","skills":["Project Management","Agile Methodology","Leadership","Strategic Management","Stakeholder Management"],"salary_min":18,"salary_max":50,"website":"https://careers.microsoft.com"},
    {"role":"Risk & Compliance Manager","company":"EY","logo":cb("ey.com"),"domain":"ey.com","skills":["Financial Risk Management","Compliance","Risk Management","MBA Finance","Data Analysis"],"salary_min":12,"salary_max":40,"website":"https://www.ey.com/careers"},

    # ── Architecture (10 jobs) ────────────────────────────────────────────────
    {"role":"Architect","company":"Hafeez Contractor Architects","logo":cb("hafeezcontractor.com"),"domain":"hafeezcontractor.com","skills":["Architecture","AutoCAD","3D Modeling","Structural Design","Urban Planning","Revit"],"salary_min":5,"salary_max":22,"website":"https://www.hafeezcontractor.com"},
    {"role":"Landscape Architect","company":"Shapoorji Pallonji","logo":cb("shapoorji.in"),"domain":"shapoorji.com","skills":["Landscape Architecture","Urban Planning","AutoCAD","Plant Knowledge","Sustainability","GIS"],"salary_min":5,"salary_max":18,"website":"https://www.shapoorji.in/careers"},
    {"role":"Urban Planner","company":"HUDCO","logo":cb("hudco.org"),"domain":"hudco.org","skills":["Urban Planning","GIS","Land Use Planning","Transportation Planning","Zoning","Community Development"],"salary_min":6,"salary_max":20,"website":"https://hudco.org/careers"},
    {"role":"Interior Architect","company":"HOK India","logo":cb("hok.com"),"domain":"hok.com","skills":["Interior Architecture","AutoCAD","Revit","Space Planning","Lighting Design","3D Modeling"],"salary_min":5,"salary_max":20,"website":"https://www.hok.com/about/careers"},
    {"role":"Sustainable Design Architect","company":"Aedas India","logo":cb("aedas.com"),"domain":"aedas.com","skills":["Sustainable Architecture","Green Building","AutoCAD","LEED Certification","Energy Efficiency","Revit"],"salary_min":6,"salary_max":22,"website":"https://www.aedas.com/en/careers"},
    {"role":"Construction Manager","company":"L&T Realty","logo":cb("lntrealty.in"),"domain":"ltrealty.in","skills":["Construction Management","Civil Engineering","Project Management","Site Supervision","Budgeting"],"salary_min":8,"salary_max":30,"website":"https://www.lntrealty.com"},
    {"role":"Heritage Conservation Architect","company":"Archaeological Survey of India","logo":cb("asi.nic.in"),"domain":"asi.nic.in","skills":["Heritage Conservation","Architectural History","AutoCAD","Research","Documentation"],"salary_min":5,"salary_max":18,"website":"https://www.asi.nic.in"},
    {"role":"BIM / Revit Specialist","company":"Stup Consultants","logo":cb("stupconsultants.com"),"domain":"stupconsultants.com","skills":["Architecture","Revit","3D Modeling","Construction Management","AutoCAD","Structural Design"],"salary_min":5,"salary_max":20,"website":"https://www.stupconsultants.com"},
    {"role":"Real Estate Designer","company":"Prestige Group","logo":cb("prestigeconstructions.com"),"domain":"prestigeconstructions.com","skills":["Architecture","Interior Design","Space Planning","AutoCAD","3D Visualization","Material Knowledge"],"salary_min":6,"salary_max":22,"website":"https://www.prestigeconstructions.com"},
    {"role":"Smart City Consultant","company":"NIUA","logo":cb("niua.org"),"domain":"niua.org","skills":["Urban Planning","GIS","Community Development","Policy Analysis","Data Analysis"],"salary_min":6,"salary_max":22,"website":"https://niua.org"},

    # ── Agriculture (10 jobs) ─────────────────────────────────────────────────
    {"role":"Agronomist","company":"Mahindra Agri","logo":cb("mahindra.com"),"domain":"mahindra.com","skills":["B.Sc Agriculture","Crop Science","Soil Management","Research","Field Management","Agronomy"],"salary_min":4,"salary_max":15,"website":"https://careers.mahindra.com"},
    {"role":"Agricultural Engineer","company":"John Deere India","logo":cb("deere.com"),"domain":"deere.com","skills":["Agricultural Engineering","Farm Machinery","Irrigation","Soil Science","Mechanical Engineering"],"salary_min":5,"salary_max":20,"website":"https://www.deere.com/en/careers"},
    {"role":"Food Technologist","company":"Nestlé India","logo":cb("nestle.in"),"domain":"nestle.in","skills":["Food Technology","Food Processing","Quality Control","Nutrition","Food Safety","FSSAI Regulations"],"salary_min":5,"salary_max":20,"website":"https://www.nestle.in/careers"},
    {"role":"Horticulturist","company":"National Horticulture Board","logo":cb("nhb.gov.in"),"domain":"nhb.gov.in","skills":["Horticulture","Plant Science","Crop Production","Soil Management","Agriculture"],"salary_min":4,"salary_max":15,"website":"https://nhb.gov.in"},
    {"role":"Soil Scientist","company":"ICAR","logo":cb("icar.org.in"),"domain":"icar.org.in","skills":["Soil Science","B.Sc Agriculture","Research","Lab Techniques","Field Management","Environmental Science"],"salary_min":5,"salary_max":18,"website":"https://icar.org.in"},
    {"role":"Agribusiness Manager","company":"ITC Agri Business","logo":cb("itcportal.com"),"domain":"itcportal.com","skills":["Agribusiness Management","Business Administration","Agricultural Economics","Supply Chain","Market Analysis"],"salary_min":6,"salary_max":22,"website":"https://www.itcportal.com/careers"},
    {"role":"Precision Agriculture Specialist","company":"CropIn","logo":cb("cropin.com"),"domain":"cropin.com","skills":["Precision Agriculture","GIS","Remote Sensing","Data Analysis","IoT","Drones","Agronomy"],"salary_min":5,"salary_max":18,"website":"https://www.cropin.com/careers"},
    {"role":"Plant Scientist","company":"IIHR","logo":cb("iihr.res.in"),"domain":"iihr.res.in","skills":["B.Sc Botany","Plant Biology","Plant Biotechnology","Research","Lab Techniques","Genetics"],"salary_min":4,"salary_max":16,"website":"https://iihr.res.in"},
    {"role":"Irrigation Engineer","company":"NWDA","logo":cb("nwda.gov.in"),"domain":"nwda.gov.in","skills":["Agricultural Engineering","Irrigation","Civil Engineering","Water Management","Field Management"],"salary_min":6,"salary_max":20,"website":"https://nwda.gov.in"},
    {"role":"Agricultural Consultant","company":"NABARD","logo":cb("nabard.org"),"domain":"nabard.org","skills":["B.Sc Agriculture","Agribusiness Management","Rural Development","Field Management","Crop Science","Research"],"salary_min":5,"salary_max":18,"website":"https://www.nabard.org/careers"},

    # ── Biotechnology (10 jobs) ───────────────────────────────────────────────
    {"role":"Biotechnologist","company":"Biocon","logo":cb("biocon.com"),"domain":"biocon.com","skills":["Biotechnology","Research","Laboratory Techniques","Genetic Engineering","Biochemistry","Cell Biology"],"salary_min":5,"salary_max":22,"website":"https://www.biocon.com/careers"},
    {"role":"Microbiologist","company":"Dr Reddy's Labs","logo":cb("drreddys.com"),"domain":"drreddys.com","skills":["Microbiology","Lab Techniques","Research","Fermentation","Quality Control","Infectious Diseases"],"salary_min":5,"salary_max":20,"website":"https://www.drreddys.com/careers"},
    {"role":"Genetic Engineer","company":"Serum Institute","logo":cb("seruminstitute.com"),"domain":"seruminstitute.com","skills":["Genetic Engineering","Bioinformatics","CRISPR","Lab Techniques","Molecular Biology","Research"],"salary_min":6,"salary_max":25,"website":"https://www.seruminstitute.com/careers"},
    {"role":"Clinical Research Scientist","company":"Cipla","logo":cb("cipla.com"),"domain":"cipla.com","skills":["Biotechnology","Research","Regulatory Affairs","Data Analysis","Medical Biotechnology"],"salary_min":6,"salary_max":22,"website":"https://www.cipla.com/careers"},
    {"role":"Bioinformatics Analyst","company":"TCS Research","logo":cb("tcs.com"),"domain":"tcs.com","skills":["Bioinformatics","Genomics","Python","R","Sequence Analysis","Machine Learning"],"salary_min":6,"salary_max":25,"website":"https://www.tcs.com/careers"},
    {"role":"Industrial Microbiologist","company":"BASF India","logo":cb("basf.com"),"domain":"basf.com","skills":["Industrial Biotechnology","Fermentation","Bioprocess Engineering","Lab Techniques","Quality Control","Research"],"salary_min":6,"salary_max":22,"website":"https://www.basf.com/in/en/jobs"},
    {"role":"Plant Biotechnologist","company":"ICRISAT","logo":cb("icrisat.org"),"domain":"icrisat.org","skills":["Plant Biotechnology","Genetics","CRISPR","Research","Agronomy","Lab Techniques"],"salary_min":5,"salary_max":18,"website":"https://www.icrisat.org/careers"},
    {"role":"Pharmaceutical Scientist","company":"Sun Pharma","logo":cb("sunpharma.com"),"domain":"sunpharma.com","skills":["Pharmacy","Biotechnology","Drug Knowledge","Quality Control","Research","Regulatory Affairs"],"salary_min":5,"salary_max":22,"website":"https://www.sunpharma.com/careers"},
    {"role":"Biopharmaceutical Researcher","company":"Wockhardt","logo":cb("wockhardt.com"),"domain":"wockhardt.com","skills":["Medical Biotechnology","Research","Laboratory Techniques","Biopharmaceuticals","Molecular Biology"],"salary_min":6,"salary_max":22,"website":"https://www.wockhardt.com/careers"},
    {"role":"Vaccine Developer","company":"Bharat Biotech","logo":cb("bharatbiotech.com"),"domain":"bharatbiotech.com","skills":["Biotechnology","Microbiology","Immunology","Research","Lab Techniques","Cell Biology"],"salary_min":6,"salary_max":25,"website":"https://www.bharatbiotech.com/careers"},

    # ── Environmental Science (10 jobs) ───────────────────────────────────────
    {"role":"Environmental Scientist","company":"TERI","logo":cb("teriin.org"),"domain":"teri.res.in","skills":["Environmental Science","Research","Data Analysis","GIS","Policy Analysis","Remote Sensing"],"salary_min":5,"salary_max":18,"website":"https://www.teriin.org/careers"},
    {"role":"Climate Change Analyst","company":"UNEP","logo":cb("unep.org"),"domain":"unep.org","skills":["Climate Science","Environmental Policy","Research","Data Analysis","Sustainability","GIS"],"salary_min":8,"salary_max":28,"website":"https://www.unep.org/about-un-environment/employment"},
    {"role":"Environmental Engineer","company":"CPCB","logo":cb("cpcb.nic.in"),"domain":"cpcb.nic.in","skills":["Environmental Engineering","Pollution Control","Water Treatment","Environmental Law","GIS","Research"],"salary_min":6,"salary_max":22,"website":"https://cpcb.nic.in"},
    {"role":"Wildlife Conservation Biologist","company":"Wildlife Trust of India","logo":cb("wti.org.in"),"domain":"wti.org.in","skills":["Wildlife Biology","Conservation Biology","Field Research","GIS","Data Analysis","Ecology"],"salary_min":4,"salary_max":16,"website":"https://www.wti.org.in/careers"},
    {"role":"EIA Consultant","company":"ERM India","logo":cb("erm.com"),"domain":"erm.com","skills":["Environmental Science","Environmental Engineering","Policy Analysis","Research","GIS","Sustainability"],"salary_min":6,"salary_max":22,"website":"https://www.erm.com/careers"},
    {"role":"Marine Biologist","company":"NIO Goa","logo":cb("nio.res.in"),"domain":"nio.res.in","skills":["Marine Science","Oceanography","Marine Biology","Field Research","Data Analysis","Environmental Science"],"salary_min":5,"salary_max":18,"website":"https://www.nio.res.in"},
    {"role":"Sustainability Manager","company":"Infosys","logo":cb("infosys.com"),"domain":"infosys.com","skills":["Environmental Policy","Sustainability","Data Analysis","Research","Project Management","Communication"],"salary_min":8,"salary_max":28,"website":"https://www.infosys.com/careers"},
    {"role":"Environmental Policy Analyst","company":"NITI Aayog","logo":cb("niti.gov.in"),"domain":"niti.gov.in","skills":["Environmental Policy","Policy Analysis","Research","Climate Science","Governance","Data Analysis"],"salary_min":6,"salary_max":22,"website":"https://niti.gov.in"},
    {"role":"Pollution Control Officer","company":"MPCB","logo":cb("mpcb.gov.in"),"domain":"mpcb.gov.in","skills":["Environmental Engineering","Pollution Control","Compliance","Environmental Law","Water Treatment"],"salary_min":5,"salary_max":18,"website":"https://mpcb.gov.in"},
    {"role":"Carbon Footprint Analyst","company":"Mahindra Sustainability","logo":cb("mahindra.com"),"domain":"mahindra.com","skills":["Climate Science","Data Analysis","Sustainability","Environmental Policy","Research"],"salary_min":6,"salary_max":22,"website":"https://careers.mahindra.com"},

    # ── Hotel Management (10 jobs) ────────────────────────────────────────────
    {"role":"Hotel Manager","company":"Taj Hotels","logo":cb("tajhotels.com"),"domain":"tajhotels.com","skills":["Hotel Management","Hospitality","Customer Service","Operations","Food & Beverage","Revenue Management"],"salary_min":6,"salary_max":25,"website":"https://careers.ihcltata.com"},
    {"role":"Food & Beverage Manager","company":"ITC Hotels","logo":cb("itchotels.com"),"domain":"itchotels.com","skills":["Hotel Management","Food & Beverage","Culinary Arts","Operations","Customer Service"],"salary_min":5,"salary_max":20,"website":"https://www.itchotels.com/careers"},
    {"role":"Event Manager","company":"Wizcraft International","logo":cb("wizcraft.com"),"domain":"wizcraft.com","skills":["Event Management","Hospitality Operations","Marketing","Logistics","Vendor Management","Budgeting"],"salary_min":4,"salary_max":18,"website":"https://www.wizcraft.com/careers"},
    {"role":"Tourism Manager","company":"Cox & Kings","logo":cb("coxandkings.com"),"domain":"coxandkings.com","skills":["Tourism Management","Customer Service","Travel Operations","Marketing","Cultural Knowledge","Communication"],"salary_min":4,"salary_max":16,"website":"https://www.coxandkings.com/careers"},
    {"role":"Executive Chef","company":"Leela Hotels","logo":cb("theleela.com"),"domain":"theleela.com","skills":["Culinary Arts","Food Preparation","Kitchen Management","Nutrition","Food Safety"],"salary_min":5,"salary_max":22,"website":"https://careers.theleela.com"},
    {"role":"Revenue Manager","company":"Marriott India","logo":cb("marriott.com"),"domain":"marriott.com","skills":["Hotel Management","Revenue Management","Data Analysis","Hospitality Operations","Finance","Marketing"],"salary_min":6,"salary_max":22,"website":"https://jobs.marriott.com"},
    {"role":"Front Office Manager","company":"Hyatt India","logo":cb("hyatt.com"),"domain":"hyatt.com","skills":["Front Office Management","Customer Service","Hotel Management","Communication","Operations","Leadership"],"salary_min":5,"salary_max":18,"website":"https://careers.hyatt.com"},
    {"role":"Hospitality Trainer","company":"IHM Mumbai","logo":cb("ihmctan.edu.in"),"domain":"ihmctan.edu.in","skills":["Hotel Management","Training","Communication","Curriculum Design","Hospitality Operations","Leadership"],"salary_min":4,"salary_max":15,"website":"https://ihmctan.edu.in"},
    {"role":"Airline Ground Staff","company":"Air India","logo":cb("airindia.in"),"domain":"airindia.in","skills":["Aviation","Customer Service","Cabin Crew Training","Communication","Safety Protocols","Hospitality"],"salary_min":4,"salary_max":15,"website":"https://www.airindia.in/careers.htm"},
    {"role":"Resort Operations Manager","company":"Club Mahindra","logo":cb("clubmahindra.com"),"domain":"clubmahindra.com","skills":["Hotel Management","Tourism Management","Operations","Customer Service","Revenue Management","Leadership"],"salary_min":6,"salary_max":22,"website":"https://www.clubmahindra.com/careers"},

    # ── Aviation (8 jobs) ─────────────────────────────────────────────────────
    {"role":"Commercial Pilot","company":"IndiGo","logo":cb("goindigo.in"),"domain":"goindigo.in","skills":["Aviation","Aeronautics","Navigation","Flight Operations","Aircraft Systems","Meteorology"],"salary_min":12,"salary_max":50,"website":"https://www.goindigo.in/information/careers.html"},
    {"role":"Air Traffic Controller","company":"AAI","logo":cb("aai.aero"),"domain":"aai.aero","skills":["Air Traffic Control","Radar Operations","Communication","Navigation","Meteorology","Aviation Safety"],"salary_min":8,"salary_max":30,"website":"https://www.aai.aero/en/careers"},
    {"role":"Aircraft Maintenance Engineer","company":"Air India Engineering","logo":cb("airindia.in"),"domain":"airindia.in","skills":["Aircraft Maintenance","Avionics","Safety Inspection","Aviation Regulations","Mechanical Systems"],"salary_min":8,"salary_max":28,"website":"https://www.airindia.in/careers.htm"},
    {"role":"Airport Operations Manager","company":"GMR Airports","logo":cb("gmrgroup.in"),"domain":"gmrgroup.in","skills":["Airport Management","Aviation Safety","Customer Service","Logistics","Operations Management"],"salary_min":8,"salary_max":28,"website":"https://careers.gmrgroup.in"},
    {"role":"Cabin Crew","company":"Vistara","logo":cb("airvistara.com"),"domain":"airvistara.com","skills":["Cabin Crew Training","Customer Service","Emergency Procedures","Safety Protocols","Hospitality","Communication"],"salary_min":4,"salary_max":14,"website":"https://www.airvistara.com/in/en/careers"},
    {"role":"Aviation Safety Manager","company":"DGCA","logo":cb("dgca.gov.in"),"domain":"dgca.gov.in","skills":["Aviation Safety Management","Safety Management","Aviation Regulations","Risk Analysis","Incident Investigation"],"salary_min":8,"salary_max":28,"website":"https://dgca.gov.in"},
    {"role":"Drone Pilot / UAV Operator","company":"ideaForge","logo":cb("ideaforge.in"),"domain":"ideaforge.in","skills":["Aviation","Navigation","Remote Sensing","Photography","Safety Management"],"salary_min":4,"salary_max":18,"website":"https://www.ideaforge.in/careers"},
    {"role":"Aeronautical Engineer","company":"HAL","logo":cb("hal-india.co.in"),"domain":"hal-india.co.in","skills":["Aerospace Engineering","Aerodynamics","Aircraft Systems","Structural Analysis","CAD","Flight Dynamics"],"salary_min":8,"salary_max":30,"website":"https://hal-india.co.in/careers"},

    # ── Animation & VFX (10 jobs) ─────────────────────────────────────────────
    {"role":"3D Animator","company":"DQ Entertainment","logo":cb("dqe.in"),"domain":"dqe.in","skills":["3D Animation","Rigging","Maya","Character Animation","Rendering","Lighting"],"salary_min":4,"salary_max":18,"website":"https://www.dqe.in/careers"},
    {"role":"VFX Artist","company":"Prime Focus Technologies","logo":cb("primefocus.com"),"domain":"primefocus.com","skills":["Visual Effects","VFX","Nuke","Compositing","Maya","After Effects","Rendering"],"salary_min":5,"salary_max":22,"website":"https://www.primefocus.com/careers"},
    {"role":"Motion Designer","company":"Publicis Sapient","logo":cb("publicissapient.com"),"domain":"publicissapient.com","skills":["Motion Graphics","After Effects","Animation","Typography","Premiere Pro","Compositing"],"salary_min":5,"salary_max":20,"website":"https://careers.publicissapient.com"},
    {"role":"Game Artist","company":"99Games","logo":cb("99games.in"),"domain":"99games.in","skills":["Game Art","3D Modeling","Texturing","Unity","Unreal Engine","Character Design"],"salary_min":4,"salary_max":18,"website":"https://www.99games.in/careers"},
    {"role":"Concept Artist","company":"Prana Studios","logo":cb("pranastudio.com"),"domain":"pranastudio.com","skills":["Concept Art","Digital Painting","Illustration","Character Design","Environment Design","Photoshop"],"salary_min":5,"salary_max":20,"website":"https://pranastudio.com/careers"},
    {"role":"Digital Film Maker","company":"Red Chillies VFX","logo":cb("redchilliesmovies.com"),"domain":"redchilliesmovies.com","skills":["Digital Film Making","VFX","Cinematography","Editing","Direction","Color Grading"],"salary_min":5,"salary_max":25,"website":"https://www.redchilliesmovies.com/vfx"},
    {"role":"Storyboard Artist","company":"Tata Elxsi","logo":cb("tataelxsi.com"),"domain":"tataelxsi.com","skills":["Animation","Illustration","Storytelling","Digital Painting","Concept Art","Character Design"],"salary_min":5,"salary_max":18,"website":"https://www.tataelxsi.com/careers"},
    {"role":"Character Designer","company":"Jadoo Works","logo":cb("jadooworks.in"),"domain":"jadooworks.in","skills":["3D Animation","Character Design","Maya","Rigging","Animation","Texturing"],"salary_min":4,"salary_max":16,"website":"https://www.jadooworks.in"},
    {"role":"VFX Supervisor","company":"Reliance Entertainment","logo":cb("relianceentertainment.net"),"domain":"relianceentertainment.net","skills":["Animation & VFX","Compositing","Nuke","Visual Effects","Leadership","Rendering"],"salary_min":12,"salary_max":40,"website":"https://www.relianceentertainment.net/careers"},
    {"role":"Animation Director","company":"Cartoon Network India","logo":cb("cartoonnetwork.com"),"domain":"cartoonnetwork.com","skills":["Animation & VFX","3D Animation","Direction","Storytelling","Maya","Leadership"],"salary_min":10,"salary_max":35,"website":"https://www.cartoonnetwork.com/careers"},

    # ── Sports Science (8 jobs) ───────────────────────────────────────────────
    {"role":"Sports Coach","company":"JSW Sports","logo":cb("jsw.in"),"domain":"jsw.in","skills":["Sports Coaching","Sports Science","Physical Training","Performance Analysis","Nutrition","Tactical Planning"],"salary_min":4,"salary_max":20,"website":"https://www.jsw.in/sports"},
    {"role":"Exercise Physiologist","company":"Gatorade Sports Science Institute","logo":cb("pepsicojobs.com"),"domain":"pepsico.com","skills":["Exercise Physiology","Sports Science","Anatomy","Performance Testing","Nutrition","Biomechanics"],"salary_min":4,"salary_max":18,"website":"https://www.pepsico.com/careers"},
    {"role":"Sports Nutritionist","company":"Olympic Gold Quest","logo":cb("olympicgoldquest.com"),"domain":"olympicgoldquest.com","skills":["Sports Nutrition","Nutrition Science","Dietetics","Sports Science","Meal Planning","Biochemistry"],"salary_min":4,"salary_max":16,"website":"https://olympicgoldquest.com"},
    {"role":"Athletic Trainer","company":"Delhi Capitals IPL","logo":cb("delhicapitals.com"),"domain":"delhicapitals.com","skills":["Athletic Training","Sports Science","Injury Prevention","Rehabilitation","Anatomy","First Aid"],"salary_min":4,"salary_max":18,"website":"https://www.delhicapitals.com/careers"},
    {"role":"Physical Education Teacher","company":"Kendriya Vidyalaya","logo":cb("kvsangathan.nic.in"),"domain":"kvsangathan.nic.in","skills":["Physical Education","Sports Science","Fitness Training","Coaching","Anatomy","Curriculum Design"],"salary_min":4,"salary_max":14,"website":"https://kvsangathan.nic.in"},
    {"role":"Sports Manager","company":"IMG Reliance","logo":cb("imgreliance.com"),"domain":"imgreliance.com","skills":["Sports Management","Event Management","Marketing","Finance","Leadership","Sponsorship Management"],"salary_min":6,"salary_max":22,"website":"https://www.imgreliance.com/careers"},
    {"role":"Performance Analyst","company":"Hockey India","logo":cb("hockey.sport"),"domain":"hockey.sport","skills":["Sports Science","Performance Analysis","Data Analysis","Coaching","Biomechanics"],"salary_min":4,"salary_max":16,"website":"https://www.hockey.sport"},
    {"role":"Fitness Consultant","company":"Cult.fit","logo":cb("cult.fit"),"domain":"cult.fit","skills":["Exercise Physiology","Fitness Training","Nutrition","Sports Science","Communication","Athletic Training"],"salary_min":3,"salary_max":14,"website":"https://careers.cult.fit"},

    # ── Journalism & Media (12 jobs) ──────────────────────────────────────────
    {"role":"News Anchor / Journalist","company":"NDTV","logo":cb("ndtv.com"),"domain":"ndtv.com","skills":["Journalism","Writing","Communication","Reporting","Research","Broadcast Media"],"salary_min":4,"salary_max":18,"website":"https://www.ndtv.com/careers"},
    {"role":"Public Relations Manager","company":"Adfactors PR","logo":cb("adfactorspr.com"),"domain":"adfactorspr.com","skills":["Public Relations","Communication","Brand Strategy","Media Relations","Crisis Management","Advertising"],"salary_min":5,"salary_max":20,"website":"https://www.adfactorspr.com/careers"},
    {"role":"Digital Journalist","company":"The Wire","logo":cb("thewire.in"),"domain":"thewire.in","skills":["Digital Journalism","Online Reporting","Social Media","Fact-Checking","Content Strategy"],"salary_min":3,"salary_max":14,"website":"https://thewire.in/about/work-with-us"},
    {"role":"Media Producer","company":"Sony Entertainment TV","logo":cb("sonyliv.com"),"domain":"sonyliv.com","skills":["Mass Communication","Broadcast Media","Television Production","Media Technology","Editing","Content Creation"],"salary_min":4,"salary_max":18,"website":"https://www.sonyliv.com/careers"},
    {"role":"Advertising Executive","company":"JWT India","logo":cb("jwt.com"),"domain":"jwt.com","skills":["Advertising","Copywriting","Brand Strategy","Campaign Management","Media Planning","Creative Direction"],"salary_min":4,"salary_max":18,"website":"https://www.jwt.com/careers"},
    {"role":"Social Media Manager","company":"Wipro Digital","logo":cb("wipro.com"),"domain":"wipro.com","skills":["Digital Marketing","Social Media","Content Marketing","Brand Strategy","Analytics","Communication"],"salary_min":4,"salary_max":18,"website":"https://careers.wipro.com"},
    {"role":"Photojournalist","company":"Press Trust of India","logo":cb("ptinews.com"),"domain":"ptinews.com","skills":["Photography","Journalism","Camera Techniques","Reporting","Photo Editing","Visual Storytelling"],"salary_min":3,"salary_max":14,"website":"https://www.ptinews.com"},
    {"role":"Radio Jockey","company":"Radio Mirchi","logo":cb("radiomirchi.com"),"domain":"radiomirchi.com","skills":["Broadcast Media","Communication","Journalism","Content Creation","Advertising"],"salary_min":3,"salary_max":14,"website":"https://www.radiomirchi.com"},
    {"role":"Content Strategist","company":"BuzzFeed India","logo":cb("buzzfeed.com"),"domain":"buzzfeed.com","skills":["Content Marketing","Writing","Digital Journalism","SEO","Social Media","Analytics"],"salary_min":4,"salary_max":16,"website":"https://www.buzzfeed.com/about/jobs"},
    {"role":"Documentary Filmmaker","company":"National Geographic India","logo":cb("nationalgeographic.com"),"domain":"nationalgeographic.com","skills":["Film Making","Cinematography","Journalism","Storytelling","Research","Editing"],"salary_min":5,"salary_max":20,"website":"https://www.nationalgeographic.com/careers"},
    {"role":"OTT Content Producer","company":"Netflix India","logo":cb("netflix.com"),"domain":"netflix.com","skills":["Film Making","Mass Communication","Storytelling","Direction","Editing","Script Writing"],"salary_min":8,"salary_max":35,"website":"https://jobs.netflix.com"},
    {"role":"Media Analyst","company":"TAM Media Research","logo":cb("tamindia.com"),"domain":"tam.tv","skills":["Mass Communication","Data Analysis","Broadcast Media","Research","Statistics","Communication"],"salary_min":4,"salary_max":16,"website":"https://www.tamindia.com"},

    # ── Banking & Finance (15 jobs) ───────────────────────────────────────────
    {"role":"Bank PO","company":"State Bank of India","logo":cb("sbi.co.in"),"domain":"sbi.co.in","skills":["Banking","Financial Products","Customer Service","Accounting","Communication","KYC"],"salary_min":6,"salary_max":18,"website":"https://www.sbi.co.in/web/careers"},
    {"role":"Investment Analyst","company":"Zerodha","logo":cb("zerodha.com"),"domain":"zerodha.com","skills":["Investment Analysis","Financial Modeling","Portfolio Management","Data Analysis","Equity Research"],"salary_min":6,"salary_max":22,"website":"https://zerodha.com/careers"},
    {"role":"Wealth Manager","company":"HDFC Bank","logo":cb("hdfcbank.com"),"domain":"hdfcbank.com","skills":["Wealth Management","Financial Planning","Investment Analysis","Portfolio Management","Client Relations","Tax Planning"],"salary_min":8,"salary_max":30,"website":"https://www.hdfcbank.com/personal/about-us/careers"},
    {"role":"Credit Analyst","company":"ICICI Bank","logo":cb("icicibank.com"),"domain":"icicibank.com","skills":["Banking","Credit Analysis","Risk Management","Financial Modeling","Compliance","Financial Products"],"salary_min":6,"salary_max":22,"website":"https://www.icicibank.com/aboutus/careers"},
    {"role":"Insurance Actuary","company":"LIC of India","logo":cb("licindia.in"),"domain":"licindia.in","skills":["Actuarial Science","Banking & Insurance","Statistics","Risk Management","Financial Mathematics","Probability"],"salary_min":8,"salary_max":35,"website":"https://licindia.in"},
    {"role":"FinTech Engineer","company":"Razorpay","logo":cb("razorpay.com"),"domain":"razorpay.com","skills":["FinTech","Blockchain","API Integration","Digital Payments","Programming","Python"],"salary_min":12,"salary_max":38,"website":"https://razorpay.com/jobs"},
    {"role":"Corporate Finance Manager","company":"KPMG","logo":cb("kpmg.com"),"domain":"kpmg.com","skills":["Corporate Finance","Financial Modeling","Valuation","Capital Budgeting","Financial Analysis","M&A"],"salary_min":12,"salary_max":40,"website":"https://home.kpmg/careers"},
    {"role":"Venture Capital Analyst","company":"Sequoia Capital India","logo":cb("sequoiacap.com"),"domain":"sequoiacap.com","skills":["Investment Analysis","Financial Modeling","Market Research","Valuation","Startup Ecosystem"],"salary_min":15,"salary_max":50,"website":"https://www.sequoiacap.com/careers"},
    {"role":"Treasury Analyst","company":"RBI","logo":cb("rbi.org.in"),"domain":"rbi.org.in","skills":["Banking","Financial Products","Risk Management","Finance","Compliance"],"salary_min":6,"salary_max":22,"website":"https://www.rbi.org.in/Scripts/Opportunities.aspx"},
    {"role":"Retail Banker","company":"Kotak Mahindra Bank","logo":cb("kotak.com"),"domain":"kotak.com","skills":["Banking","Customer Service","Financial Products","CASA","KYC","Communication"],"salary_min":4,"salary_max":15,"website":"https://www.kotak.com/en/careers"},
    {"role":"Derivatives Trader","company":"NSE India","logo":cb("nseindia.com"),"domain":"nseindia.com","skills":["Investment Analysis","Financial Risk Management","Derivatives","Quantitative Analysis","Finance"],"salary_min":10,"salary_max":40,"website":"https://www.nseindia.com/careers"},
    {"role":"Mortgage Specialist","company":"HDFC Ltd","logo":cb("hdfc.com"),"domain":"hdfc.com","skills":["Banking","Finance","Financial Products","Customer Service","Credit Analysis","Communication"],"salary_min":5,"salary_max":18,"website":"https://www.hdfc.com/careers"},
    {"role":"Investment Banking Analyst","company":"Axis Bank","logo":cb("axisbank.com"),"domain":"axisbank.com","skills":["Investment Banking","Financial Modeling","Valuation","M&A","DCF","Capital Markets"],"salary_min":10,"salary_max":38,"website":"https://careers.axisbank.com"},
    {"role":"Private Equity Analyst","company":"Warburg Pincus India","logo":cb("warburgpincus.com"),"domain":"warburgpincus.com","skills":["Investment Analysis","Corporate Finance","Financial Modeling","Valuation","Deal Structuring"],"salary_min":15,"salary_max":55,"website":"https://warburgpincus.com/careers"},
    {"role":"Compliance Officer","company":"SEBI","logo":cb("sebi.gov.in"),"domain":"sebi.gov.in","skills":["Compliance","Financial Risk Management","Regulatory Affairs","Banking & Insurance","Legal Research","Finance"],"salary_min":8,"salary_max":28,"website":"https://www.sebi.gov.in"},

    # ── Public Administration / Defense / Social Work (15 jobs) ───────────────
    {"role":"IAS Officer","company":"UPSC / Govt of India","logo":cb("upsc.gov.in"),"domain":"upsc.gov.in","skills":["Public Administration","Leadership","Policy Analysis","Communication","Governance","Civil Services"],"salary_min":8,"salary_max":30,"website":"https://www.upsc.gov.in"},
    {"role":"IPS Officer","company":"Ministry of Home Affairs","logo":cb("mha.gov.in"),"domain":"mha.gov.in","skills":["Public Administration","Leadership","Physical Fitness","Defense Studies","Communication","Governance"],"salary_min":7,"salary_max":25,"website":"https://mha.gov.in"},
    {"role":"Defense Officer","company":"Indian Army","logo":cb("joinindianarmy.nic.in"),"domain":"joinindianarmy.nic.in","skills":["Defense Studies","Leadership","Physical Fitness","Strategy","Team Management","Military Science"],"salary_min":7,"salary_max":25,"website":"https://joinindianarmy.nic.in"},
    {"role":"Indian Navy Officer","company":"Indian Navy","logo":cb("joinindiannavy.gov.in"),"domain":"joinindiannavy.gov.in","skills":["Defense Studies","Navigation","Military Science","Leadership","Physical Fitness","Strategy"],"salary_min":7,"salary_max":25,"website":"https://www.joinindiannavy.gov.in"},
    {"role":"Police Inspector","company":"State Police Services","logo":cb("police.gov.in"),"domain":"police.gov.in","skills":["Public Administration","Leadership","Criminal Law","Physical Fitness","Communication"],"salary_min":5,"salary_max":18,"website":"https://www.police.gov.in"},
    {"role":"Urban Administrator","company":"MCGM","logo":cb("mcgm.gov.in"),"domain":"mcgm.gov.in","skills":["Urban Administration","Urban Planning","Public Policy","Governance","GIS","Municipal Management"],"salary_min":6,"salary_max":22,"website":"https://portal.mcgm.gov.in"},
    {"role":"Policy Analyst","company":"NITI Aayog","logo":cb("niti.gov.in"),"domain":"niti.gov.in","skills":["Policy Analysis","Research","Governance","Data Analysis","Communication","Public Administration"],"salary_min":6,"salary_max":25,"website":"https://niti.gov.in"},
    {"role":"Social Worker / NGO Manager","company":"CRY","logo":cb("cry.org"),"domain":"cry.org","skills":["Social Work","NGO Management","Community Development","Advocacy","Fundraising","Communication"],"salary_min":3,"salary_max":15,"website":"https://www.cry.org/careers"},
    {"role":"Rural Development Officer","company":"NABARD","logo":cb("nabard.org"),"domain":"nabard.org","skills":["Rural Development","Community Development","Social Work","Agricultural Policy","Field Work","Project Management"],"salary_min":5,"salary_max":18,"website":"https://www.nabard.org/careers"},
    {"role":"Disaster Management Specialist","company":"NDMA","logo":cb("ndma.gov.in"),"domain":"ndma.gov.in","skills":["Disaster Management","Emergency Planning","Risk Assessment","Crisis Communication","Leadership","Logistics"],"salary_min":6,"salary_max":22,"website":"https://ndma.gov.in"},
    {"role":"Foreign Service Officer","company":"Ministry of External Affairs","logo":cb("mea.gov.in"),"domain":"mea.gov.in","skills":["International Relations","Diplomacy","Public Administration","Communication","Political Science"],"salary_min":8,"salary_max":30,"website":"https://www.mea.gov.in/careers"},
    {"role":"Human Rights Activist","company":"Human Rights Watch India","logo":cb("hrw.org"),"domain":"hrw.org","skills":["Human Rights","Social Work","Advocacy","Research","Communication","Policy Analysis"],"salary_min":4,"salary_max":16,"website":"https://www.hrw.org/jobs"},
    {"role":"Child Welfare Officer","company":"UNICEF India","logo":cb("unicef.org"),"domain":"unicef.org","skills":["Child Welfare","Social Work","Community Development","Child Development","Policy Analysis","Communication"],"salary_min":6,"salary_max":22,"website":"https://www.unicef.org/careers"},
    {"role":"Social Entrepreneur","company":"Ashoka India","logo":cb("ashoka.org"),"domain":"ashoka.org","skills":["Social Entrepreneurship","Business Development","NGO Management","Leadership","Impact Measurement","Fundraising"],"salary_min":4,"salary_max":20,"website":"https://www.ashoka.org/en-in/careers"},
    {"role":"Intelligence Bureau Officer","company":"Ministry of Home Affairs","logo":cb("mha.gov.in"),"domain":"mha.gov.in","skills":["Intelligence Studies","National Security","Data Analysis","Research","Communication","Defense Studies"],"salary_min":7,"salary_max":25,"website":"https://mha.gov.in"},

    # ── Data Science & AI (extra) ─────────────────────────────────────────────
    {"role":"Research Scientist – AI","company":"DeepMind","logo":cb("deepmind.com"),"domain":"deepmind.com","skills":["Machine Learning","Deep Learning","Python","Research","Neural Networks","Algorithms"],"salary_min":25,"salary_max":60,"website":"https://deepmind.com/careers"},
    {"role":"Data Science Lead","company":"Walmart Labs","logo":cb("walmart.com"),"domain":"walmart.com","skills":["Data Science","Machine Learning","Python","Big Data","SQL","Statistical Analysis"],"salary_min":18,"salary_max":45,"website":"https://careers.walmart.com"},
    {"role":"MLOps Engineer","company":"Uber India","logo":cb("uber.com"),"domain":"uber.com","skills":["Machine Learning","DevOps","Python","Cloud Computing","CI/CD","Model Deployment"],"salary_min":18,"salary_max":45,"website":"https://www.uber.com/in/en/careers"},
    {"role":"Quant Analyst","company":"Tower Research Capital","logo":cb("tower-research.com"),"domain":"tower-research.com","skills":["B.Sc Mathematics","Statistical Analysis","Python","Financial Modeling","Algorithms","Data Analysis"],"salary_min":20,"salary_max":60,"website":"https://www.tower-research.com/open-positions"},
    {"role":"Business Intelligence Analyst","company":"Ola","logo":cb("olacabs.com"),"domain":"olacabs.com","skills":["Business Intelligence","Data Analytics","SQL","Power BI","Tableau","Data Analysis"],"salary_min":8,"salary_max":25,"website":"https://ola.careers"},
    {"role":"AR/VR Developer","company":"Tata Elxsi","logo":cb("tataelxsi.com"),"domain":"tataelxsi.com","skills":["Programming","3D Modeling","Unity","Game Design","Computer Vision","Mobile App Development"],"salary_min":10,"salary_max":30,"website":"https://www.tataelxsi.com/careers"},
]

# ── Skill Map ──────────────────────────────────────────────────────────────
SKILL_MAP = {
    "Computer Science Engineering":["Programming","Data Structures","Algorithms","Software Development","Problem Solving","System Design","Object-Oriented Programming","Database Management"],
    "Software Engineering":["Programming","Software Development","Agile Methodology","Version Control","Testing","CI/CD","System Design","Code Review"],
    "Mechanical Engineering":["CAD","Manufacturing","Thermodynamics","Product Design","Fluid Mechanics","Mechanical Systems","AutoCAD","FEA"],
    "Electrical Engineering":["Circuit Design","Power Systems","Electronics","PLC Programming","Automation","VLSI","Embedded Systems","Control Systems"],
    "Civil Engineering":["Structural Analysis","AutoCAD","Construction Management","Project Management","Surveying","Material Science","Urban Planning","CAD"],
    "Artificial Intelligence":["Machine Learning","Deep Learning","NLP","Computer Vision","Python","AI Algorithms","Neural Networks","Feature Engineering"],
    "Data Science":["Data Analysis","Machine Learning","Statistics","Python","Visualization","Big Data","SQL","R","Data Mining"],
    "Robotics Engineering":["Robotics","Mechatronics","Embedded Systems","Programming","Control Systems","Automation","Sensors","Motion Planning"],
    "Aerospace Engineering":["Fluid Mechanics","Thermodynamics","Structural Analysis","CAD","Propulsion","Aerodynamics","Flight Dynamics","MATLAB"],
    "Information Technology":["Networking","Database","System Administration","Cloud Computing","IT Support","Cybersecurity","Linux","Windows Server"],
    "Mechatronics":["Mechanical Systems","Electronics","Programming","Control Systems","Robotics","CAD","Embedded Systems","Automation"],
    "Electronics Engineering":["Circuit Design","VLSI","Embedded Systems","Signal Processing","PCB Design","Microcontrollers","Electronics"],
    "MBBS":["Clinical Skills","Diagnosis","Patient Care","Anatomy","Medicine","Surgery Basics","Physiology","Pharmacology"],
    "Nursing":["Patient Care","Clinical Skills","Healthcare","Medication Management","Emergency Care","Empathy","Wound Care","Vital Signs"],
    "Pharmacy":["Drug Knowledge","Clinical Chemistry","Patient Counseling","Regulatory Affairs","Pharmacology","Drug Dispensing","Quality Control"],
    "Physiotherapy":["Rehabilitation","Anatomy","Patient Care","Exercise Therapy","Manual Therapy","Electrotherapy","Sports Injury"],
    "Biomedical Science":["Research","Laboratory Techniques","Data Analysis","Medical Knowledge","Biostatistics","Genetics","Molecular Biology"],
    "Radiology":["Medical Imaging","Diagnosis","CT Scan","MRI","X-Ray Interpretation","Clinical Skills","Radiation Safety"],
    "Medical Laboratory Technology":["Lab Techniques","Diagnostic Testing","Sample Analysis","Quality Control","Microbiology","Hematology"],
    "Dentistry":["Dental Procedures","Patient Care","Anatomy","Clinical Skills","Oral Surgery","Orthodontics"],
    "Public Health":["Epidemiology","Health Policy","Community Health","Research","Data Analysis","Biostatistics","Health Promotion"],
    "Occupational Therapy":["Occupational Therapy","Rehabilitation","Patient Care","Anatomy","Therapeutic Activities","Assessment"],
    "B.Sc Computer Science":["Programming","Mathematics","Problem Solving","Algorithms","Software","Database","Web Development"],
    "B.Sc Mathematics":["Mathematical Analysis","Statistics","Calculus","Linear Algebra","Problem Solving","Probability","Research"],
    "B.Sc Physics":["Quantum Mechanics","Optics","Thermodynamics","Research","Lab Work","Mathematical Physics"],
    "B.Sc Chemistry":["Organic Chemistry","Lab Techniques","Research","Chemical Analysis","Safety","Biochemistry"],
    "B.Sc Psychology":["Behavioral Analysis","Research","Counseling","Assessment","Communication","Experimental Psychology"],
    "B.A English Literature":["Writing","Critical Analysis","Communication","Research","Editing","Content Writing"],
    "B.A Sociology":["Social Research","Data Collection","Critical Thinking","Communication","Policy Analysis","Community Studies"],
    "B.A Political Science":["Policy Analysis","Research","Critical Thinking","Public Speaking","International Relations","Governance"],
    "B.Sc Statistics":["Statistical Analysis","Data Modeling","R/Python","Probability","Research","Quantitative Methods"],
    "B.A Journalism":["Journalism","Writing","Research","Communication","Reporting","Media","Photography"],
    "B.Sc Botany":["Plant Biology","Ecology","Lab Techniques","Research","Taxonomy","Genetics","Field Work"],
    "B.Sc Zoology":["Animal Biology","Ecology","Lab Techniques","Research","Wildlife","Genetics","Taxonomy"],
    "B.Com":["Accounting","Financial Reporting","Business Law","Economics","Commerce","Tally","Taxation"],
    "Accounting":["Bookkeeping","Tax Planning","Auditing","Financial Reporting","Accounting Software","Tally","GST"],
    "Finance":["Financial Modeling","Investment Analysis","Valuation","Risk Management","Portfolio Management","Excel","Bloomberg"],
    "Business Administration":["Strategic Planning","Operations","Leadership","Business Strategy","Management","Communication"],
    "Marketing":["Digital Marketing","Brand Strategy","Market Analysis","SEO","Campaign Management","Social Media","Content Marketing"],
    "Banking":["Financial Products","Risk Assessment","Customer Service","Regulatory Compliance","Loans","Credit Analysis"],
    "Investment Analysis":["Financial Modeling","Valuation","Deal Structuring","Portfolio Management","Research","Equity Research"],
    "Entrepreneurship":["Business Development","Innovation","Leadership","Financial Planning","Market Research","Networking"],
    "International Business":["Global Markets","Cross-cultural Communication","Trade Finance","International Law","Strategy","Export-Import"],
    "Retail Management":["Retail Operations","Inventory Management","Customer Service","Sales","Visual Merchandising"],
    "E-Commerce":["Online Marketing","Digital Payments","Inventory Management","Web Development","SEO","Customer Experience"],
    "Supply Chain Management":["Logistics","Procurement","Inventory Management","ERP","Operations","Vendor Management"],
    "Criminal Law":["Legal Research","Advocacy","Case Analysis","Court Procedures","Criminal Procedure","Evidence Law"],
    "Corporate Law":["Contract Drafting","Legal Research","Compliance","Negotiation","Corporate Governance","M&A"],
    "Constitutional Law":["Constitutional Analysis","Legal Research","Advocacy","Judicial Process","Rights","Litigation"],
    "Cyber Law":["IT Law","Data Privacy","Cybercrime","Legal Research","Compliance","GDPR","Data Protection"],
    "Intellectual Property Law":["IP Rights","Patent Filing","Trademark","Legal Research","IP Strategy","Copyright"],
    "Environmental Law":["Environmental Policy","Legal Research","Compliance","Advocacy","Sustainability","Regulatory Affairs"],
    "International Law":["International Relations","Treaty Law","Legal Research","Diplomacy","Human Rights","Trade Law"],
    "Family Law":["Family Law","Legal Research","Mediation","Advocacy","Child Custody","Communication"],
    "Tax Law":["Taxation","Legal Research","GST","Income Tax","Compliance","Contract Drafting","Financial Law"],
    "Graphic Design":["Adobe Creative Suite","Typography","Illustration","Brand Design","Visual Communication","Photoshop","Illustrator"],
    "UI/UX Design":["User Research","Prototyping","Wireframing","Design Thinking","Figma","Usability Testing","Adobe XD"],
    "Animation":["3D Animation","Rigging","Motion Graphics","Storytelling","Animation Software","After Effects","Maya"],
    "Game Design":["Game Development","Unity","C++","3D Modeling","Level Design","Game Mechanics","Unreal Engine"],
    "Fashion Design":["Textile Knowledge","Illustration","Pattern Making","Brand Strategy","Trend Analysis","Garment Construction"],
    "Interior Design":["Space Planning","3D Visualization","Material Knowledge","CAD","Design Thinking","AutoCAD","SketchUp"],
    "Film Making":["Cinematography","Editing","Storytelling","Direction","Production Management","Premiere Pro"],
    "Animation & VFX":["VFX","3D Animation","Compositing","Motion Graphics","Nuke","Maya","Visual Effects"],
    "Photography":["Camera Techniques","Lighting","Photo Editing","Photoshop","Composition","Visual Storytelling"],
    "Product Design":["Industrial Design","CAD","Prototyping","User Research","3D Modeling","Design Thinking"],
    "Brand Design":["Graphic Design","Typography","Brand Identity","Logo Design","Visual Communication","Illustrator"],
    "Motion Graphics":["After Effects","Motion Design","Animation","Typography","Premiere Pro","Compositing"],
    "3D Animation":["3D Modeling","Rigging","Maya","Blender","Character Animation","Rendering","Lighting"],
    "Visual Effects":["VFX","Nuke","Compositing","3D Animation","Maya","After Effects","Rendering"],
    "Game Art":["3D Modeling","Texturing","Character Design","Unity","Unreal Engine","Digital Painting"],
    "Concept Art":["Digital Painting","Illustration","Character Design","Environment Design","Photoshop"],
    "Digital Film Making":["Cinematography","Editing","Direction","Script Writing","Premiere Pro","Color Grading"],
    "Clinical Psychology":["Clinical Assessment","Therapy Techniques","Mental Health","Diagnosis","Research","CBT","Psychotherapy"],
    "Counseling Psychology":["Counseling","Active Listening","Therapeutic Techniques","Mental Health","Communication","Group Therapy"],
    "Behavioral Psychology":["Behavioral Analysis","Research","Cognitive Techniques","Assessment","Therapy","Behavior Modification"],
    "Child Psychology":["Child Development","Play Therapy","Assessment","Counseling","Communication","Developmental Psychology"],
    "Industrial Psychology":["Organizational Behavior","HR Analytics","Assessment","Training","Leadership","Work Psychology"],
    "Mental Health Research":["Research Methodology","Data Analysis","Mental Health","Neuroscience","Clinical Trials","Psychiatry"],
    "Forensic Psychology":["Criminal Psychology","Assessment","Behavioral Analysis","Legal Knowledge","Research"],
    "Neuropsychology":["Brain Research","Neuroscience","Clinical Assessment","Data Analysis","Research Methodology","Therapy"],
    "B.Ed":["Teaching Methods","Curriculum Design","Classroom Management","Assessment","Communication","Pedagogy"],
    "M.Ed":["Educational Research","Curriculum Development","Leadership","Assessment","Policy","Educational Administration"],
    "Educational Psychology":["Learning Theory","Assessment","Counseling","Motivation","Research","Cognitive Development"],
    "Curriculum Design":["Instructional Design","Learning Objectives","Assessment Design","E-Learning","Content Development","LMS"],
    "Educational Technology":["E-Learning Platforms","Digital Tools","Instructional Design","LMS","EdTech","Video Production"],
    "Special Education":["Inclusive Education","Child Development","IEP Planning","Communication","Patience","Assessment"],
    "Early Childhood Education":["Child Development","Pedagogy","Play-Based Learning","Communication","Patience","Curriculum Design"],
    "Educational Leadership":["Leadership","School Management","Policy","Curriculum Development","Team Building","Strategic Planning"],
    "Web Development":["HTML","CSS","JavaScript","React","Node.js","Database","REST API","Git"],
    "Mobile App Development":["iOS","Android","Flutter","React Native","Swift","Kotlin","Firebase"],
    "Cloud Computing":["AWS","Azure","GCP","DevOps","Containerization","Microservices","Serverless","Terraform"],
    "DevOps":["Docker","Kubernetes","CI/CD","Automation","Cloud Platforms","Monitoring","Jenkins","Ansible"],
    "Cyber Security":["Network Security","Ethical Hacking","Risk Analysis","Compliance","Forensics","Penetration Testing","SIEM"],
    "Machine Learning":["Python","Deep Learning","TensorFlow","Feature Engineering","Model Deployment","PyTorch","Scikit-learn"],
    "Data Analytics":["Data Analysis","Python","SQL","Power BI","Tableau","Statistics","Machine Learning","Excel"],
    "Artificial Intelligence Engineering":["AI Algorithms","Machine Learning","Python","NLP","Computer Vision","Deep Learning"],
    "Big Data Analytics":["Hadoop","Spark","Data Analysis","Python","SQL","Machine Learning","Cloud Computing"],
    "Natural Language Processing":["NLP","Python","Deep Learning","Text Mining","BERT","Transformers","Sentiment Analysis"],
    "Business Intelligence":["Power BI","Tableau","SQL","Data Warehousing","ETL","Data Modeling","Reporting","Excel"],
    "MBA Finance":["Financial Strategy","Corporate Finance","Investment Management","Risk","Valuation","M&A","Financial Planning"],
    "MBA Marketing":["Marketing Strategy","Brand Management","Digital Marketing","Consumer Behavior","Analytics","CRM"],
    "MBA HR":["Talent Management","Organizational Development","Employee Relations","Training","HR Analytics","Recruitment"],
    "MBA Operations":["Supply Chain","Process Optimization","Project Management","Quality Management","Logistics","Six Sigma"],
    "MBA Business Analytics":["Data Analytics","Business Intelligence","Strategic Planning","Forecasting","Visualization","Power BI"],
    "Project Management":["PMP","Agile Methodology","Scrum","Risk Management","Stakeholder Management","Budgeting"],
    "Strategic Management":["Business Strategy","Leadership","Market Analysis","Financial Planning","Operations","Decision Making"],
    "Operations Management":["Supply Chain","Process Optimization","Lean Management","Project Management","Logistics","Quality Control"],
    "Architecture":["AutoCAD","3D Modeling","Structural Design","Urban Planning","Revit","Building Design","Sustainability"],
    "Urban Planning":["Urban Planning","GIS","Land Use Planning","Transportation Planning","Zoning","Community Development"],
    "Landscape Architecture":["Landscape Design","Urban Planning","AutoCAD","Plant Knowledge","Sustainability","Site Planning","GIS"],
    "Interior Architecture":["AutoCAD","Revit","3D Modeling","Space Planning","Lighting Design","Material Knowledge"],
    "Sustainable Architecture":["Green Building","AutoCAD","Revit","Environmental Design","LEED Certification","Energy Efficiency"],
    "Heritage Conservation":["Architectural History","Conservation Techniques","AutoCAD","Research","Cultural Heritage","Documentation"],
    "Construction Management":["Project Management","AutoCAD","Site Supervision","Budgeting","Structural Analysis","Safety Management"],
    "B.Sc Agriculture":["Crop Science","Soil Management","Research","Field Management","Agronomy","Pest Management"],
    "Agricultural Engineering":["Farm Machinery","Irrigation","Soil Science","Crop Technology","Agricultural Systems"],
    "Food Technology":["Food Processing","Quality Control","Nutrition","Lab Techniques","Food Safety","FSSAI Regulations"],
    "Horticulture":["Plant Science","Soil Management","Crop Production","Landscape Design","Pest Management","Agriculture"],
    "Agribusiness Management":["Farm Management","Agricultural Economics","Supply Chain","Business Strategy","Market Analysis"],
    "Soil Science":["Soil Analysis","Agriculture","Environmental Science","Lab Techniques","Research","Field Management"],
    "Precision Agriculture":["GIS","Remote Sensing","Data Analysis","IoT","Drones","Agronomy","Soil Science"],
    "Biotechnology":["Research","Laboratory Techniques","Genetic Engineering","Biochemistry","Cell Biology","Bioinformatics"],
    "Microbiology":["Microbiology","Lab Techniques","Research","Sterilization","Fermentation","Infectious Diseases"],
    "Genetic Engineering":["Molecular Biology","CRISPR","PCR","Bioinformatics","Lab Techniques","Research","Genetics"],
    "Bioinformatics":["Genomics","Python","R","Sequence Analysis","Proteomics","Machine Learning","Biological Data"],
    "Industrial Biotechnology":["Bioprocess Engineering","Fermentation","Biochemistry","Quality Control","Lab Techniques","Research"],
    "Medical Biotechnology":["Molecular Biology","Research","Lab Techniques","Clinical Trials","Biopharmaceuticals","Genetics"],
    "Plant Biotechnology":["Plant Genetics","CRISPR","Tissue Culture","Research","Agronomy","Lab Techniques"],
    "Environmental Science":["Environmental Analysis","Research","GIS","Data Analysis","Policy Analysis","Remote Sensing"],
    "Environmental Engineering":["Pollution Control","Water Treatment","Environmental Law","GIS","Research","Sustainability"],
    "Climate Science":["Climatology","Environmental Research","Data Analysis","GIS","Atmospheric Science","Sustainability"],
    "Wildlife Biology":["Field Research","Ecology","Animal Behavior","Conservation","GIS","Data Analysis","Taxonomy"],
    "Conservation Biology":["Wildlife Biology","Ecology","Field Research","GIS","Environmental Policy","Data Analysis"],
    "Environmental Policy":["Policy Analysis","Environmental Law","Research","Advocacy","Sustainability","Climate Policy"],
    "Marine Science":["Oceanography","Marine Biology","Field Research","Data Analysis","GIS","Environmental Science"],
    "Hotel Management":["Hospitality","Customer Service","Operations","Food & Beverage","Front Office","Event Management"],
    "Tourism Management":["Tourism Planning","Customer Service","Travel Operations","Marketing","Cultural Knowledge"],
    "Culinary Arts":["Food Preparation","Kitchen Management","Nutrition","Menu Design","Food Safety","Pastry Arts"],
    "Event Management":["Event Planning","Logistics","Vendor Management","Marketing","Budgeting","Customer Service"],
    "Hospitality Operations":["Hotel Management","Customer Service","Food & Beverage","Operations","Team Management","Revenue Management"],
    "Front Office Management":["Customer Service","Reservations","Communication","Hotel Operations","Problem Solving"],
    "Aviation":["Aeronautics","Navigation","Flight Operations","Aircraft Systems","Aviation Safety","Meteorology"],
    "Airport Management":["Operations Management","Aviation Safety","Customer Service","Project Management","Logistics"],
    "Air Traffic Control":["Aviation Safety","Radar Operations","Communication","Navigation","Meteorology","Emergency Procedures"],
    "Aircraft Maintenance":["Avionics","Mechanical Systems","Safety Inspection","Aviation Regulations","Engineering"],
    "Cabin Crew Training":["Customer Service","Emergency Procedures","Safety Protocols","Communication","Hospitality","First Aid"],
    "Aviation Safety Management":["Safety Management","Aviation Regulations","Risk Analysis","Incident Investigation","Emergency Planning"],
    "Sports Science":["Sports Science","Coaching","Physical Training","Performance Analysis","Nutrition","Biomechanics"],
    "Sports Coaching":["Coaching","Performance Analysis","Leadership","Sports Science","Motivation","Tactical Planning"],
    "Sports Management":["Event Management","Marketing","Finance","Leadership","Sports Law","Sponsorship Management"],
    "Sports Nutrition":["Nutrition Science","Dietetics","Sports Science","Meal Planning","Biochemistry","Performance Analysis"],
    "Exercise Physiology":["Exercise Science","Anatomy","Nutrition","Performance Testing","Rehabilitation","Biomechanics"],
    "Athletic Training":["Sports Science","Injury Prevention","Rehabilitation","Anatomy","Exercise Physiology","First Aid"],
    "Physical Education":["Sports Science","Fitness Training","Coaching","Anatomy","Curriculum Design","Communication"],
    "Journalism":["Journalism","Writing","Research","Communication","Reporting","Media","Content Creation"],
    "Mass Communication":["Media Production","Broadcasting","Public Relations","Communication","Advertising","PR"],
    "Digital Journalism":["Online Reporting","Social Media","SEO","Multimedia Journalism","Content Strategy","Fact-Checking"],
    "Broadcast Media":["Television Production","Radio Broadcasting","Media Technology","Journalism","Content Creation","Editing"],
    "Advertising":["Copywriting","Brand Strategy","Media Planning","Digital Advertising","Market Research","Creative Direction"],
    "Public Relations":["Media Relations","Communication","Brand Strategy","Crisis Management","Press Releases","Stakeholder Management"],
    "Banking & Insurance":["Banking","Insurance","Financial Products","Risk Assessment","Customer Service","Actuarial Science"],
    "Investment Banking":["Investment Analysis","Financial Modeling","Valuation","M&A","Deal Structuring","Capital Markets","DCF"],
    "Wealth Management":["Financial Planning","Investment Analysis","Portfolio Management","Tax Planning","Client Relations"],
    "Financial Risk Management":["Risk Modeling","Derivatives","Quantitative Analysis","Financial Modeling","Compliance","Excel"],
    "Actuarial Science":["Statistics","Risk Management","Financial Mathematics","Probability","Data Analysis","Insurance","Excel"],
    "Corporate Finance":["Financial Modeling","Valuation","Capital Budgeting","Financial Analysis","Excel","DCF","Risk Management"],
    "FinTech":["Financial Technology","Blockchain","API Integration","Data Analysis","Python","Digital Payments"],
    "Public Administration":["Governance","Public Policy","Leadership","Communication","Administration","Civil Services"],
    "Civil Services":["Public Administration","Policy Analysis","Leadership","Current Affairs","Essay Writing","Governance"],
    "Policy Analysis":["Research","Data Analysis","Governance","Report Writing","Critical Thinking","Communication"],
    "International Relations":["Diplomacy","Foreign Policy","Research","Communication","Political Science","International Law"],
    "Public Finance":["Budgeting","Fiscal Policy","Financial Management","Economics","Accounting","Policy Analysis"],
    "Governance & Ethics":["Public Policy","Ethics","Leadership","Policy Analysis","Accountability","Governance"],
    "Urban Administration":["Urban Planning","Public Policy","Administration","Governance","GIS","Municipal Management"],
    "Defense Studies":["Leadership","Strategy","Physical Fitness","Team Management","Defense Systems","Military Science"],
    "Military Science":["Leadership","Strategy","Physical Fitness","Defense Systems","Team Management","Tactical Planning"],
    "Strategic Studies":["Geopolitics","Military Strategy","Research","Policy Analysis","International Relations"],
    "National Security":["Security Analysis","Policy Analysis","Intelligence","Strategy","Geopolitics","Communication"],
    "Intelligence Studies":["Research","Data Analysis","National Security","Geopolitics","Critical Thinking","Communication"],
    "Disaster Management":["Emergency Planning","Risk Assessment","Crisis Communication","Logistics","Leadership","First Aid"],
    "Social Work":["Community Development","Social Research","Counseling","Policy Analysis","NGO Management","Field Work"],
    "NGO Management":["Project Management","Fundraising","Community Development","Advocacy","Leadership","Communication"],
    "Community Development":["Social Research","Community Engagement","Project Management","Advocacy","NGO Management"],
    "Human Rights":["Human Rights Law","Advocacy","Research","International Law","Policy Analysis","Communication"],
    "Rural Development":["Community Development","Agricultural Policy","Project Management","Field Work","Social Research"],
    "Social Entrepreneurship":["Business Development","Impact Measurement","Fundraising","Leadership","Innovation"],
    "Child Welfare":["Child Development","Social Work","Counseling","Child Protection","Policy Analysis","Community Outreach"],
}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.get_json()
    username = data.get("username","").strip()
    email = data.get("email","").strip().lower()
    password = data.get("password","")
    if not username or not email or not password:
        return jsonify({"success":False,"message":"All fields are required."})
    if len(password) < 6:
        return jsonify({"success":False,"message":"Password must be at least 6 characters."})
    conn = get_db()
    try:
        conn.execute("INSERT INTO users (username,email,password) VALUES (?,?,?)",
                     (username, email, hash_password(password)))
        conn.commit()
        return jsonify({"success":True,"message":"Account created successfully!"})
    except sqlite3.IntegrityError:
        return jsonify({"success":False,"message":"Email already registered."})
    finally:
        conn.close()

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email","").strip().lower()
    password = data.get("password","")
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE email=? AND password=?",
                        (email, hash_password(password))).fetchone()
    conn.close()
    if user:
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return jsonify({"success":True,"username":user["username"]})
    return jsonify({"success":False,"message":"Invalid email or password."})

@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"success":True})

@app.route("/api/recommend", methods=["POST"])
def recommend():
    data = request.get_json()
    selected_skills = data.get("skills", [])
    salary_min = float(data.get("salary_min", 2))
    salary_max = float(data.get("salary_max", 50))
    results = []
    for job in JOB_DATASET:
        if job["salary_min"] > salary_max or job["salary_max"] < salary_min:
            continue
        score = 0
        jsl = [s.lower() for s in job["skills"]]
        for skill in selected_skills:
            for js in jsl:
                if skill.lower() in js or js in skill.lower():
                    score += 2; break
        if score == 0:
            continue
        mid_job = (job["salary_min"]+job["salary_max"])/2
        mid_user = (salary_min+salary_max)/2
        salary_match = max(0, 1 - abs(mid_job - mid_user)/30)
        score += salary_match * 3
        job_out = dict(job)
        job_out["score"] = round(score, 2)
        # Ensure domain is always present
        if not job_out.get("domain"):
            job_out["domain"] = job_out.get("logo","").replace("https://logo.clearbit.com/","")
        results.append(job_out)
    results.sort(key=lambda x: x["score"], reverse=True)
    return jsonify({"success":True,"jobs":results[:30]})

if __name__ == "__main__":
    init_db()
    print(f"📊 Job dataset loaded: {len(JOB_DATASET)} jobs across all domains")
    print("🚀 Career Guidance App → http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
