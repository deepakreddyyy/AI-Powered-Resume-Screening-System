import os
import sys
import subprocess

# Ensure dependencies are available for the script run
def check_dependencies():
    for pkg, pip_name in [("docx", "python-docx"), ("reportlab", "reportlab")]:
        try:
            __import__(pkg)
        except ImportError:
            print(f"Installing package '{pip_name}' for mock resume generation...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])

# Run dependency installer
check_dependencies()

from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# Import paths from config
from config import SAMPLE_RESUMES_DIR, SAMPLE_JDS_DIR

# Define job descriptions
JDS = {
    "software_engineer_jd.txt": """
Job Title: Senior Python Software Engineer
Required Experience: 5+ years of relevant experience
Required Education: Bachelor's or Master's degree in Computer Science or related field
Core Requirements:
- Build scalable backend APIs and services using Python, Django, Flask, or FastAPI.
- Manage databases such as PostgreSQL or MySQL.
- Deploy applications to cloud infrastructures, specifically AWS (Amazon Web Services).
- Proficient in development tools like Git, GitHub, Docker, Kubernetes, and CI/CD pipelines.
- Experience with agile frameworks and scrum methodologies.
- Excellent communication and collaborative team player.
Preferred Technologies: Python, Django, PostgreSQL, AWS, Docker, Git.
""",
    "data_scientist_jd.txt": """
Job Title: Data Scientist / ML Engineer
Required Experience: 3+ years in machine learning and data analysis
Required Education: Master's or Ph.D. in Data Science, Statistics, Mathematics, or Computer Science
Core Requirements:
- Develop predictive ML models using Python, Pandas, NumPy, Scikit-Learn (sklearn).
- Experience in Deep Learning with PyTorch, TensorFlow, or Keras.
- Strong knowledge of Natural Language Processing (NLP) and Computer Vision libraries.
- Ability to query large datasets using SQL (MySQL/PostgreSQL) and work with Big Data.
- Strong problem-solving, analytical thinking, and public speaking skills.
Preferred Technologies: Python, Scikit-Learn, PyTorch, TensorFlow, Pandas, SQL.
"""
}

# Define candidates
CANDIDATES = [
    # 1. John Doe - High match for Python Software Engineer
    {
        "name": "John Doe",
        "format": "pdf",
        "filename": "john_doe_resume.pdf",
        "text": """
JOHN DOE - SENIOR PYTHON DEVELOPER
Email: john.doe@email.com | Phone: 123-456-7890 | Boston, MA

PROFESSIONAL SUMMARY
Experienced backend engineer with over 6 years of experience building scalable enterprise web applications in Python. Deep expertise in web APIs, microservices, cloud deployments, and database optimization.

EXPERIENCE
Senior Software Engineer | Tech Solutions Inc. | 2021 - Present
- Architected and built REST APIs using Python, Django, and FastAPI, improving performance by 40%.
- Managed and optimized PostgreSQL database structures, reducing query response times.
- Containerized development and deployment workflows using Docker, Git, and Kubernetes.
- Collaborated in an Agile Scrum team of 8 engineers.

Software Engineer | CodeCorp | 2019 - 2021
- Developed web applications with Python and Flask.
- Deployed services to AWS (Amazon Web Services) utilizing EC2, S3, and RDS.
- Built automated test suites, implementing CI/CD pipelines in Jenkins.

EDUCATION
Master of Science in Computer Science | Boston University | 2017 - 2019
Bachelor of Science in Software Engineering | Northeastern University | 2013 - 2017

TECHNICAL SKILLS
- Programming Languages: Python, SQL, Javascript, HTML, Bash
- Frameworks: Django, Flask, FastAPI
- Databases: PostgreSQL, MySQL, Redis
- Tools & Cloud: AWS, Docker, Kubernetes, Git, GitHub, Jenkins, Jira
- Methodologies: Agile, Scrum, DevOps

CERTIFICATIONS
- AWS Certified Solutions Architect
- Certified Scrum Master (CSM)
"""
    },
    # 2. Jane Smith - High match for Data Scientist
    {
        "name": "Jane Smith",
        "format": "pdf",
        "filename": "jane_smith_resume.pdf",
        "text": """
JANE SMITH - DATA SCIENTIST / ML ENGINEER
Email: jane.smith@email.com | Phone: 987-654-3210 | New York, NY

PROFESSIONAL SUMMARY
Data Scientist with 5 years of experience applying machine learning, statistical modeling, and deep learning algorithms to solve complex business problems. Passionate about NLP and computer vision.

EXPERIENCE
Lead Data Scientist | Analytics Lab | 2022 - Present
- Designed and deployed predictive ML models using Python, Scikit-Learn, and Pandas.
- Implemented deep learning neural networks for NLP projects using PyTorch and Transformers.
- Queried large datasets using SQL and PostgreSQL, building visual reports in Matplotlib and Seaborn.
- Presented analysis results to executive leadership, demonstrating strong presentation skills.

Data Scientist | DataDrive | 2021 - 2022
- Analyzed consumer data using NumPy, Pandas, and Scipy.
- Built computer vision classifier models using TensorFlow and OpenCV.
- Structured data cleaning pipelines, boosting training speed by 30%.

EDUCATION
Ph.D. in Statistics | Columbia University | 2017 - 2021
Master of Science in Data Science | NYU | 2015 - 2017

TECHNICAL SKILLS
- Languages: Python, R, SQL, C++
- Libraries: Scikit-Learn, Pandas, NumPy, PyTorch, TensorFlow, Keras, NLTK, SpaCy, Matplotlib
- Databases: PostgreSQL, MongoDB, MySQL
- Technical Skills: Machine Learning, Deep Learning, Natural Language Processing, Statistical Analysis
- Soft Skills: Communication, Presentation, Analytical Thinking
"""
    },
    # 3. Bob Johnson - Product Manager (Mismatch for coding, matches business/management)
    {
        "name": "Bob Johnson",
        "format": "docx",
        "filename": "bob_johnson_resume.docx",
        "text": """
BOB JOHNSON - PRODUCT MANAGER
Email: bob.johnson@email.com | Phone: 555-019-2834 | Chicago, IL

SUMMARY
Strategic Product Manager with 8 years of experience leading cross-functional teams to deliver cloud-based B2B SaaS products. Experienced in Agile, Scrum, and user-centric designs.

EXPERIENCE
Product Manager | CloudSystems | 2020 - Present
- Define product roadmaps and strategy based on market research.
- Lead 3 agile scrum teams as Product Owner, writing detailed user stories in Jira.
- Coordinated product launch that increased active users by 50%.
- Demonstrated excellent communication and cross-functional leadership.

Associate Product Manager | BizTech | 2018 - 2020
- Managed product backlog, collaborating with development teams using Trello.
- Tracked product metrics, analyzing user feedback to prioritize feature requests.

EDUCATION
Master of Business Administration (MBA) | University of Chicago | 2016 - 2018
Bachelor of Arts in Business Administration | Northwestern University | 2012 - 2016

SKILLS & TOOLS
- Management: Product Strategy, Roadmap, Agile Development, Scrum, Project Management
- Tools: Jira, Confluence, Trello, Slack
- Soft Skills: Leadership, Communication, Collaboration, Negotiation, Problem Solving

CERTIFICATIONS
- Certified Scrum Product Owner (CSPO)
- Project Management Professional (PMP)
"""
    },
    # 4. Alice Williams - DevOps Specialist
    {
        "name": "Alice Williams",
        "format": "docx",
        "filename": "alice_williams_resume.docx",
        "text": """
ALICE WILLIAMS - DEVOPS ENGINEER
Email: alice.w@email.com | Phone: 222-333-4444 | Seattle, WA

SUMMARY
Infrastructure and DevOps specialist with 4 years of experience automating server deployments, managing cloud systems, and maintaining CI/CD pipelines.

EXPERIENCE
DevOps Engineer | CloudOps | 2022 - Present
- Provisioned cloud infrastructure on AWS using Terraform and CloudFormation.
- Built and maintained CI/CD pipelines using Jenkins, Git, and GitLab.
- Containerized services using Docker and orchestrated them using Kubernetes.
- Wrote automation scripts in Python and Bash.

System Administrator | NetCorp | 2020 - 2022
- Managed Linux servers, configuring network security and firewall rules.
- Maintained configuration management scripts using Ansible.
- Monitored application health using Prometheus and Grafana.

EDUCATION
Bachelor of Science in Computer Engineering | University of Washington | 2016 - 2020

TECHNICAL SKILLS
- Cloud Platforms: AWS, Azure, Google Cloud (GCP)
- Infrastructure: Terraform, Ansible, Docker, Kubernetes
- CI/CD: Jenkins, GitLab CI, GitHub Actions
- Languages: Python, Bash, Shell, Go, HTML, CSS
- Operating Systems: Linux, Unix, Windows
"""
    },
    # 5. Charlie Brown - Junior Software Developer
    {
        "name": "Charlie Brown",
        "format": "txt",
        "filename": "charlie_brown_resume.txt",
        "text": """
CHARLIE BROWN - JUNIOR DEVELOPER
Email: charlie.b@email.com | Phone: 333-444-5555 | Austin, TX

SUMMARY
Recent computer science graduate with internship experience. Eager to work as a Software Engineer, writing Python and Javascript.

EXPERIENCE
Software Engineering Intern | StartUp Labs | Jan 2025 - May 2025
- Developed features for backend APIs using Python and Flask.
- Wrote unit tests, improving coverage by 15%.
- Fixed UI bugs, working with HTML, CSS, and Git.

EDUCATION
Bachelor of Science in Computer Science | UT Austin | 2021 - 2025

TECHNICAL SKILLS
- Languages: Python, Java, Javascript, SQL, HTML, CSS
- Frameworks: Flask, React
- Tools: Git, GitHub, VS Code
- Soft Skills: Teamwork, Adaptability, Problem Solving, Willingness to Learn
"""
    },
    # 6. David Miller - Frontend Engineer
    {
        "name": "David Miller",
        "format": "txt",
        "filename": "david_miller_resume.txt",
        "text": """
DAVID MILLER - SENIOR FRONTEND DEVELOPER
Email: david.m@email.com | Phone: 444-555-6666 | San Francisco, CA

SUMMARY
Frontend Engineer with 6 years of experience building beautiful, responsive, and performant user interfaces. Expert in React and modern CSS.

EXPERIENCE
Senior Frontend Developer | DesignWeb | 2021 - Present
- Built web applications using React, Redux, and TypeScript.
- Styled layouts with Tailwind CSS, Bootstrap, and Styled Components.
- Bundled assets with Webpack and Vite, boosting site load speeds.
- Collaborated in Git, reviewing pull requests.

Frontend Developer | PixelCorp | 2019 - 2021
- Created web pages using Javascript, HTML5, and CSS3.
- Implemented responsive design, ensuring cross-browser compatibility.

EDUCATION
Bachelor of Science in Web Design | San Francisco State University | 2015 - 2019

TECHNICAL SKILLS
- Frontend: React, Redux, Angular, Vue, Javascript, TypeScript, HTML, CSS, SASS
- Styling: Tailwind CSS, Bootstrap, Material UI
- Tools: Git, npm, Webpack, Vite, VS Code
"""
    },
    # 7. Emily Davis - Marketing Coordinator (Mismatched Profile)
    {
        "name": "Emily Davis",
        "format": "txt",
        "filename": "emily_davis_resume.txt",
        "text": """
EMILY DAVIS - DIGITAL MARKETING SPECIALIST
Email: emily.d@email.com | Phone: 777-888-9999 | Miami, FL

SUMMARY
Creative Marketing Specialist with 3 years of experience managing social media campaigns, SEO, and content creation.

EXPERIENCE
Marketing Specialist | BrandGrowth | 2023 - Present
- Managed social media profiles (LinkedIn, Instagram) increasing engagement by 40%.
- Conducted SEO keyword research, writing blog articles that ranked on Google page 1.
- Analyzed campaign performance using Google Analytics, creating weekly Excel reports.

Marketing Coordinator | AdAgency | 2021 - 2023
- Drafted newsletter email campaigns, managing subscriber lists.
- Organized company events and webinars, designing promotional material.

EDUCATION
Bachelor of Science in Marketing | University of Miami | 2017 - 2021

SKILLS
- Marketing: Social Media Management, SEO, Content Writing, Email Marketing, Market Research
- Tools: Google Analytics, Mailchimp, Canva, Excel, PowerPoint
- Soft Skills: Creativity, Communication, Organization, Time Management
"""
    },
    # 8. Frank Wilson - Java Backend Developer
    {
        "name": "Frank Wilson",
        "format": "docx",
        "filename": "frank_wilson_resume.docx",
        "text": """
FRANK WILSON - SENIOR JAVA DEVELOPER
Email: frank.w@email.com | Phone: 888-999-0000 | Denver, CO

SUMMARY
Backend Java developer with 7 years of experience building secure, scalable microservices.

EXPERIENCE
Senior Developer | FinanceHub | 2020 - Present
- Built microservices using Java, Spring Boot, and Spring Cloud.
- Structured SQL queries and maintained database systems in Oracle and MySQL.
- Deployed applications to AWS cloud using Jenkins CI/CD.
- Used Git and Gitlab for code reviews.

Software Developer | SafeBank | 2017 - 2020
- Developed backend software in Java and C++.
- Maintained legacy databases, writing complex SQL procedures.

EDUCATION
Bachelor of Science in Computer Science | University of Colorado | 2013 - 2017

TECHNICAL SKILLS
- Programming Languages: Java, C++, SQL, XML
- Frameworks: Spring, Spring Boot, Hibernate
- Databases: Oracle, MySQL, SQL Server
- Cloud & Devops: AWS, Jenkins, Docker, Git, GitLab
"""
    },
    # 9. Grace Taylor - Database Administrator
    {
        "name": "Grace Taylor",
        "format": "pdf",
        "filename": "grace_taylor_resume.pdf",
        "text": """
GRACE TAYLOR - SENIOR DATABASE ADMINISTRATOR
Email: grace.t@email.com | Phone: 111-222-3333 | Atlanta, GA

SUMMARY
Database Administrator with 9 years of experience. Expert in SQL, database optimization, query tuning, and cloud database administration.

EXPERIENCE
Lead DBA | DataFortress | 2018 - Present
- Monitored and optimized enterprise database performance on PostgreSQL, Oracle, and MySQL.
- Handled replication, clustering, backups, and disaster recovery.
- Migrated on-premise databases to cloud platforms: AWS RDS and Aurora.
- Wrote automation scripts in Python and SQL.

Database Administrator | SysCorp | 2015 - 2018
- Configured and maintained Microsoft SQL Server and Postgres databases.
- Tuned complex SQL queries, improving batch job speeds.

EDUCATION
Master of Science in Information Systems | Georgia Tech | 2013 - 2015
Bachelor of Science in Computer Science | Emory University | 2009 - 2013

TECHNICAL SKILLS
- Databases: PostgreSQL, Oracle, MySQL, SQL Server, Redis, Cassandra
- SQL: Query Optimization, Indexing, Stored Procedures, PL/SQL
- Cloud: AWS RDS, AWS Aurora, Azure SQL
- Scripting: Python, Shell, Bash, PL/pgSQL
"""
    },
    # 10. Corrupted/Unsupported Resume
    {
        "name": "Corrupted Candidate",
        "format": "pdf",
        "filename": "corrupted_resume.pdf",
        "text": "This is a corrupted PDF simulation. It is actually just a plain text file written with a .pdf extension, which will cause standard PDF readers to throw parsing exceptions."
    }
]

def generate_pdf(filename, text):
    """
    Generates a PDF resume using ReportLab canvas.
    """
    path = os.path.join(SAMPLE_RESUMES_DIR, filename)
    try:
        c = canvas.Canvas(path, pagesize=letter)
        width, height = letter
        
        # Simple text draw line by line
        textobject = c.beginText()
        textobject.setTextOrigin(50, height - 50)
        textobject.setFont("Helvetica", 10)
        
        for line in text.split('\n'):
            # Basic page wrap check (keep it simple for samples)
            if textobject.getY() < 50:
                c.drawText(textobject)
                c.showPage()
                textobject = c.beginText()
                textobject.setTextOrigin(50, height - 50)
                textobject.setFont("Helvetica", 10)
            textobject.textLine(line.strip())
            
        c.drawText(textobject)
        c.save()
        print(f"Generated PDF: {path}")
    except Exception as e:
        print(f"Error generating PDF {path}: {e}")

def generate_docx(filename, text):
    """
    Generates a DOCX resume using python-docx.
    """
    path = os.path.join(SAMPLE_RESUMES_DIR, filename)
    try:
        doc = Document()
        for paragraph in text.split('\n'):
            p_text = paragraph.strip()
            if p_text:
                doc.add_paragraph(p_text)
        doc.save(path)
        print(f"Generated DOCX: {path}")
    except Exception as e:
        print(f"Error generating DOCX {path}: {e}")

def generate_txt(filename, text):
    """
    Generates a TXT resume.
    """
    path = os.path.join(SAMPLE_RESUMES_DIR, filename)
    try:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"Generated TXT: {path}")
    except Exception as e:
        print(f"Error generating TXT {path}: {e}")

def main():
    # 1. Create Job Descriptions
    for filename, content in JDS.items():
        path = os.path.join(SAMPLE_JDS_DIR, filename)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content.strip())
        print(f"Generated Job Description: {path}")
        
    # 2. Create Candidate Resumes
    for cand in CANDIDATES:
        fmt = cand["format"]
        name = cand["name"]
        filename = cand["filename"]
        text = cand["text"].strip()
        
        # Handle special corrupted file simulation
        if name == "Corrupted Candidate":
            # Write plain text but with .pdf extension to simulate corruption
            path = os.path.join(SAMPLE_RESUMES_DIR, filename)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"Generated Simulated Corrupted PDF: {path}")
            continue
            
        if fmt == "pdf":
            generate_pdf(filename, text)
        elif fmt == "docx":
            generate_docx(filename, text)
        elif fmt == "txt":
            generate_txt(filename, text)

if __name__ == "__main__":
    main()
