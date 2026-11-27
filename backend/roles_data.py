"""Preset job roles and sample resume data for quick resume evaluation."""

PRESET_ROLES = {
    "fullstack_developer": {
        "title": "Full Stack Developer (React + Python)",
        "description": (
            "We are looking for a Full Stack Developer proficient in React, TypeScript or JavaScript, "
            "HTML5, CSS3, and Python backend frameworks such as FastAPI, Django, or Flask. "
            "Experience designing REST APIs, working with PostgreSQL or MongoDB, Docker, Git, "
            "CI/CD pipelines, automated testing, and cloud deployment on AWS or GCP is required. "
            "Strong problem-solving, Agile collaboration, and performance optimization skills are valued."
        ),
    },
    "ai_ml_engineer": {
        "title": "AI / NLP Engineer",
        "description": (
            "Seeking an AI / NLP Engineer with hands-on experience in Python, Natural Language Processing, "
            "scikit-learn, NLTK, spaCy, Transformers, LLMs, TF-IDF, embeddings, and PyTorch or TensorFlow. "
            "Responsibilities include building text classification, information extraction, RAG pipelines, "
            "evaluating ML models, deploying inference services with FastAPI and Docker, and working with SQL/NoSQL stores."
        ),
    },
    "frontend_react_developer": {
        "title": "Frontend React Developer",
        "description": (
            "Hiring a Frontend Developer skilled in React, Redux or Context API, JavaScript ES6+, TypeScript, "
            "Vite or Webpack, responsive CSS, Tailwind CSS, accessibility (WCAG), REST/GraphQL integration, "
            "and frontend testing with Jest or Vitest. Experience optimizing Core Web Vitals and collaborating with UI/UX teams."
        ),
    },
    "data_scientist": {
        "title": "Data Scientist",
        "description": (
            "Looking for a Data Scientist experienced in Python, Pandas, NumPy, scikit-learn, statistics, "
            "A/B testing, feature engineering, predictive modeling, SQL, and data visualization (Matplotlib, Tableau, Power BI). "
            "Experience communicating insights to stakeholders and deploying ML pipelines in cloud environments."
        ),
    },
    "devops_cloud_engineer": {
        "title": "DevOps / Cloud Engineer",
        "description": (
            "Seeking a DevOps Engineer experienced with AWS or Azure, Docker, Kubernetes, Terraform, "
            "CI/CD (GitHub Actions, Jenkins), Linux, Bash, Python scripting, Prometheus, Grafana, "
            "and infrastructure automation, security, and observability."
        ),
    },
}

SAMPLE_RESUME_TEXT = """Aarav Sharma
Bengaluru, India | aarav.sharma@email.com | +91 98765 43210
github.com/aaravsharma | linkedin.com/in/aaravsharma

SUMMARY
Results-driven Full Stack & NLP Software Engineer with 3+ years of experience building scalable web applications in React and Python. Skilled in FastAPI, scikit-learn, NLTK, REST APIs, and cloud deployment.

EXPERIENCE
Software Engineer | FinPulse Technologies | Jan 2023 - Present
- Built an automated document parsing and NLP classification service using Python, FastAPI, TF-IDF, and scikit-learn, reducing manual review time by 45%.
- Developed interactive analytics dashboards in React, JavaScript, and CSS, improving user task completion speed by 30%.
- Designed PostgreSQL schemas and Redis caching layers handling 120k+ daily API requests with 99.9% uptime.
- Containerized microservices using Docker and configured GitHub Actions CI/CD pipelines.

Junior Web Developer | CloudCraft Labs | Jun 2021 - Dec 2022
- Implemented responsive UI components in React and TypeScript for a SaaS CRM platform serving 15,000+ users.
- Integrated REST APIs built with Flask and MongoDB, cutting average page load latency by 25%.
- Wrote unit and integration tests using pytest and Jest, increasing code coverage from 52% to 84%.

PROJECTS
AI Resume & Job Matcher
- Created an end-to-end resume analyzer using Python NLP (NLTK, TF-IDF, Cosine Similarity) and React frontend.

EDUCATION
B.Tech in Computer Science & Engineering | NIT Surathkal | 2017 - 2021

SKILLS
Python, JavaScript, TypeScript, React, FastAPI, Flask, Node.js, HTML5, CSS3, SQL, PostgreSQL, MongoDB, Redis, scikit-learn, NLTK, NLP, TF-IDF, Docker, Git, GitHub Actions, AWS, REST API, Agile
"""
