"""Comprehensive skills database for resume analysis."""

TECHNICAL_SKILLS = {
    'programming_languages': [
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'c',
        'ruby', 'php', 'swift', 'kotlin', 'go', 'golang', 'rust', 'scala',
        'r', 'matlab', 'perl', 'shell', 'bash', 'powershell', 'sql',
        'html', 'css', 'sass', 'less', 'dart', 'objective-c', 'assembly',
        'haskell', 'erlang', 'elixir', 'clojure', 'groovy', 'lua', 'julia',
        'cobol', 'fortran', 'vba', 'apex', 'solidity',
    ],
    'frameworks': [
        'react', 'angular', 'vue', 'vue.js', 'next.js', 'nuxt.js', 'svelte',
        'django', 'flask', 'fastapi', 'express', 'node.js', 'spring',
        'spring boot', 'asp.net', '.net', 'laravel', 'rails', 'ruby on rails',
        'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy',
        'bootstrap', 'tailwind', 'material ui', 'redux', 'jquery',
        'nest.js', 'fastify', 'ember', 'backbone', 'stencil',
        'hibernate', 'mybatis', 'celery', 'pytest', 'jest',
        'selenium', 'playwright', 'cypress', 'flutter', 'react native',
        'xamarin', 'ionic', 'electron',
    ],
    'databases': [
        'mysql', 'postgresql', 'sqlite', 'mongodb', 'redis', 'cassandra',
        'elasticsearch', 'oracle', 'sql server', 'mssql', 'dynamodb',
        'firebase', 'neo4j', 'couchdb', 'mariadb', 'influxdb',
        'cockroachdb', 'supabase', 'planetscale', 'fauna', 'airtable',
    ],
    'cloud': [
        'aws', 'amazon web services', 'azure', 'microsoft azure',
        'google cloud', 'gcp', 'heroku', 'digitalocean', 'linode',
        'cloudflare', 'vercel', 'netlify', 'firebase', 'kubernetes',
        'docker', 'terraform', 'ansible', 'jenkins', 'ci/cd',
        'github actions', 'gitlab ci', 'circleci', 'travis ci',
        'pulumi', 'serverless', 'lambda', 'ec2', 's3', 'rds',
    ],
    'tools': [
        'git', 'github', 'gitlab', 'bitbucket', 'jira', 'confluence',
        'slack', 'postman', 'swagger', 'vs code', 'visual studio',
        'intellij', 'eclipse', 'pycharm', 'jupyter', 'linux', 'unix',
        'nginx', 'apache', 'webpack', 'vite', 'babel', 'eslint',
        'prettier', 'sonarqube', 'grafana', 'kibana', 'prometheus',
        'figma', 'sketch', 'adobe xd', 'photoshop', 'illustrator',
        'tableau', 'power bi', 'excel', 'notion', 'trello', 'asana',
    ],
    'data_science': [
        'machine learning', 'deep learning', 'natural language processing',
        'nlp', 'computer vision', 'data analysis', 'data visualization',
        'statistics', 'big data', 'hadoop', 'spark', 'kafka', 'airflow',
        'opencv', 'matplotlib', 'seaborn', 'plotly', 'hugging face',
        'transformers', 'bert', 'gpt', 'llm', 'rag', 'langchain',
        'feature engineering', 'model deployment', 'mlops', 'data mining',
    ],
    'security': [
        'cybersecurity', 'penetration testing', 'ethical hacking',
        'owasp', 'ssl/tls', 'oauth', 'jwt', 'encryption', 'firewalls',
        'vulnerability assessment', 'siem', 'soc', 'iso 27001',
    ],
}

SOFT_SKILLS = [
    'leadership', 'communication', 'teamwork', 'problem solving',
    'critical thinking', 'time management', 'adaptability', 'creativity',
    'collaboration', 'analytical', 'attention to detail', 'project management',
    'mentoring', 'agile', 'scrum', 'presentation', 'negotiation',
    'customer service', 'decision making', 'conflict resolution',
    'emotional intelligence', 'strategic planning', 'innovation',
    'cross-functional', 'stakeholder management', 'public speaking',
    'documentation', 'research', 'self-motivated', 'detail-oriented',
]

ACTION_VERBS = [
    'achieved', 'accelerated', 'built', 'created', 'designed', 'developed',
    'implemented', 'improved', 'increased', 'launched', 'led', 'managed',
    'optimized', 'reduced', 'spearheaded', 'streamlined', 'transformed',
    'delivered', 'deployed', 'engineered', 'established', 'generated',
    'mentored', 'oversaw', 'pioneered', 'produced', 'revamped', 'scaled',
    'secured', 'automated', 'collaborated', 'coordinated', 'crafted',
    'executed', 'facilitated', 'integrated', 'migrated', 'modernized',
    'negotiated', 'overhaul', 'refactored', 'resolved', 'rewrote',
    'architected', 'championed', 'drove', 'expanded', 'grew', 'hired',
    'influenced', 'partnered', 'presented', 'published', 'trained',
]

DEGREE_LEVELS = {
    'phd': ['ph.d', 'phd', 'doctor of philosophy', 'doctoral', 'd.sc'],
    'masters': ["master's", "master of", "m.s.", "m.e.", "m.tech", "mba",
                "m.com", "msc", "m.sc", "m.ca", "m.phil"],
    'bachelors': ["bachelor's", "bachelor of", "b.s.", "b.e.", "b.tech",
                  "b.com", "bsc", "b.a.", "b.ca", "be", "btech", "bsc"],
    'diploma': ['diploma', 'associate', 'certificate', 'polytechnic'],
}

SECTION_HEADERS = {
    'summary': ['summary', 'objective', 'profile', 'about me', 'overview',
                'career objective', 'professional summary'],
    'experience': ['experience', 'employment', 'work history',
                   'professional experience', 'career history', 'work experience'],
    'education': ['education', 'academic background', 'qualification',
                  'academic qualifications', 'educational background'],
    'skills': ['skills', 'technical skills', 'competencies', 'technologies',
               'proficiencies', 'core skills', 'key skills', 'skill set'],
    'projects': ['projects', 'personal projects', 'academic projects',
                 'portfolio', 'key projects', 'notable projects'],
    'certifications': ['certifications', 'certificates', 'awards',
                       'achievements', 'licenses', 'accreditations'],
    'languages': ['languages', 'spoken languages', 'language proficiency'],
    'interests': ['interests', 'hobbies', 'activities', 'extracurricular'],
    'contact': ['contact', 'contact information', 'personal details'],
}

ALL_SKILLS_FLAT = []
for category_skills in TECHNICAL_SKILLS.values():
    ALL_SKILLS_FLAT.extend(category_skills)
ALL_SKILLS_FLAT.extend(SOFT_SKILLS)
