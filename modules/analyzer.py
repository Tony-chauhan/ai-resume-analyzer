"""Core resume analysis engine — NLP-based scoring, skills extraction, improvements."""

import re
from .skills_db import (TECHNICAL_SKILLS, SOFT_SKILLS, ACTION_VERBS,
                         DEGREE_LEVELS, ALL_SKILLS_FLAT)
from .parser import extract_contact_info, detect_sections


# ─────────────────────────────────────────────────────────────────────────────
# Public entry-point
# ─────────────────────────────────────────────────────────────────────────────

def analyze_resume(text: str, job_description: str | None = None) -> dict:
    text_lower = text.lower()

    contact = extract_contact_info(text)
    sections = detect_sections(text)
    skills = _extract_skills(text_lower)
    experience = _analyze_experience(text, sections)
    education = _analyze_education(text_lower)
    keywords = _extract_keywords(text_lower)

    scores = _calculate_scores(text, contact, sections, skills, experience, education)
    improvements = _generate_improvements(text, contact, sections, skills, scores)
    strengths = _identify_strengths(scores, skills, experience)
    weaknesses = _identify_weaknesses(improvements)

    job_match = None
    if job_description and job_description.strip():
        job_match = _match_job(text_lower, skills, keywords, job_description)

    return {
        'scores': scores,
        'skills': skills,
        'experience': experience,
        'education': education,
        'contact': contact,
        'keywords': keywords,
        'improvements': improvements,
        'strengths': strengths,
        'weaknesses': weaknesses,
        'sections_found': list(sections.keys()),
        'word_count': len(text.split()),
        'job_match': job_match,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Skills Extraction
# ─────────────────────────────────────────────────────────────────────────────

def _extract_skills(text_lower: str) -> dict:
    found: dict = {cat: [] for cat in TECHNICAL_SKILLS}
    found['soft'] = []

    for category, skills_list in TECHNICAL_SKILLS.items():
        for skill in skills_list:
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            if re.search(pattern, text_lower):
                found[category].append(skill)

    for skill in SOFT_SKILLS:
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found['soft'].append(skill)

    return found


def _all_found_skills(skills: dict) -> list:
    result = []
    for v in skills.values():
        result.extend(v)
    return result


# ─────────────────────────────────────────────────────────────────────────────
# Experience Analysis
# ─────────────────────────────────────────────────────────────────────────────

def _analyze_experience(text: str, sections: dict) -> dict:
    text_lower = text.lower()

    # Try to find stated years of experience
    years_patterns = [
        r'(\d+)\+?\s*years?\s+of\s+experience',
        r'(\d+)\+?\s*years?\s+experience',
        r'experience\s+of\s+(\d+)\+?\s*years?',
        r'(\d+)\+?\s*years?\s+in\s+\w+',
    ]
    estimated_years = 0
    for pat in years_patterns:
        m = re.search(pat, text_lower)
        if m:
            estimated_years = int(m.group(1))
            break

    # Action verb count
    action_verb_count = sum(
        1 for v in ACTION_VERBS
        if re.search(r'\b' + re.escape(v) + r'\b', text_lower)
    )

    # Quantifiable achievements: %, $, x multiplier, numbers followed by units
    achievements = re.findall(
        r'\b\d+\s*%|\$\s*\d+[\d,]*|\d+x\b|\d+\s*(million|billion|thousand|k\b)',
        text, re.IGNORECASE
    )

    # Date range detection for experience entries
    date_ranges = re.findall(
        r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{4}'
        r'|\d{4}\s*[-–]\s*(\d{4}|present|current)',
        text_lower
    )

    return {
        'estimated_years': estimated_years,
        'action_verbs_count': action_verb_count,
        'quantifiable_achievements': len(achievements),
        'date_ranges': len(date_ranges),
        'has_experience_section': 'experience' in sections,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Education Analysis
# ─────────────────────────────────────────────────────────────────────────────

def _analyze_education(text_lower: str) -> dict:
    highest_degree = None
    for level, keywords in DEGREE_LEVELS.items():
        if any(kw in text_lower for kw in keywords):
            highest_degree = level
            break

    degree_score_map = {'phd': 100, 'masters': 85, 'bachelors': 70, 'diploma': 50}

    return {
        'highest_degree': highest_degree,
        'degree_score': degree_score_map.get(highest_degree, 30),
        'has_education_section': any(
            kw in text_lower for kw in ['education', 'academic', 'university', 'college']
        ),
    }


# ─────────────────────────────────────────────────────────────────────────────
# Keyword Extraction (frequency-based, stop-word filtered)
# ─────────────────────────────────────────────────────────────────────────────

_STOP_WORDS = {
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
    'of', 'with', 'by', 'from', 'is', 'was', 'are', 'were', 'be', 'been',
    'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
    'should', 'may', 'might', 'can', 'i', 'my', 'me', 'we', 'our', 'you',
    'your', 'it', 'its', 'this', 'that', 'these', 'those', 'as', 'not',
    'also', 'am', 'into', 'than', 'so', 'up', 'if', 'about', 'which',
    'they', 'he', 'she', 'his', 'her', 'their', 'us', 'its', 'via', 'using',
    'use', 'used', 'work', 'worked', 'working', 'team', 'new', 'good',
}


def _extract_keywords(text_lower: str) -> list:
    words = re.findall(r'\b[a-z][a-z+#.\-]{2,}\b', text_lower)
    freq: dict = {}
    for w in words:
        if w not in _STOP_WORDS:
            freq[w] = freq.get(w, 0) + 1
    return [w for w, _ in sorted(freq.items(), key=lambda x: x[1], reverse=True)[:25]]


# ─────────────────────────────────────────────────────────────────────────────
# Scoring Engine
# ─────────────────────────────────────────────────────────────────────────────

def _calculate_scores(text, contact, sections, skills, experience, education) -> dict:
    # ── Contact (0-100) ──────────────────────────────────────────────────────
    contact_score = 0
    if contact['emails']:    contact_score += 30
    if contact['phones']:    contact_score += 25
    if contact['linkedin']:  contact_score += 25
    if contact['github']:    contact_score += 10
    if contact['website']:   contact_score += 10
    contact_score = min(100, contact_score)

    # ── Skills (0-100) ───────────────────────────────────────────────────────
    total_skills = len(_all_found_skills(skills))
    skills_score = min(100, total_skills * 5)

    # ── Experience (0-100) ───────────────────────────────────────────────────
    exp_score = 0
    if experience['has_experience_section']:       exp_score += 20
    if experience['date_ranges'] >= 1:             exp_score += 10
    verb_count = experience['action_verbs_count']
    exp_score += min(30, verb_count * 4)
    quant = experience['quantifiable_achievements']
    exp_score += min(30, quant * 10)
    exp_score += min(10, experience['estimated_years'] * 2)
    exp_score = min(100, exp_score)

    # ── Education (0-100) ────────────────────────────────────────────────────
    edu_score = education['degree_score']

    # ── Format (0-100) ───────────────────────────────────────────────────────
    word_count = len(text.split())
    format_score = 0
    if 350 <= word_count <= 900:   format_score += 25
    elif 200 <= word_count <= 1200: format_score += 15
    else:                           format_score += 5
    format_score += min(35, len(sections) * 7)
    if 'summary' in sections:     format_score += 15
    if 'projects' in sections:    format_score += 15
    if 'certifications' in sections: format_score += 10
    format_score = min(100, format_score)

    # ── ATS (0-100) ──────────────────────────────────────────────────────────
    ats_score = 0
    if contact['emails']:          ats_score += 15
    required_sections = {'experience', 'education', 'skills'}
    present = required_sections & set(sections.keys())
    ats_score += len(present) * 15
    if total_skills >= 8:          ats_score += 20
    elif total_skills >= 4:        ats_score += 10
    if word_count >= 300:          ats_score += 10
    if verb_count >= 5:            ats_score += 10
    ats_score += format_score // 8
    ats_score = min(100, ats_score)

    # ── Overall (weighted average) ────────────────────────────────────────────
    overall = int(
        contact_score  * 0.12 +
        skills_score   * 0.25 +
        exp_score      * 0.30 +
        edu_score      * 0.13 +
        format_score   * 0.10 +
        ats_score      * 0.10
    )

    return {
        'overall':    overall,
        'ats':        ats_score,
        'contact':    contact_score,
        'skills':     skills_score,
        'experience': exp_score,
        'education':  edu_score,
        'format':     format_score,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Improvements Generator
# ─────────────────────────────────────────────────────────────────────────────

def _generate_improvements(text, contact, sections, skills, scores) -> list:
    improvements = []
    word_count = len(text.split())
    total_skills = len(_all_found_skills(skills))

    def add(priority, category, title, description, suggestion):
        improvements.append({
            'priority': priority,
            'category': category,
            'title': title,
            'description': description,
            'suggestion': suggestion,
        })

    # Critical
    if not contact['emails']:
        add('critical', 'Contact',
            'Missing Email Address',
            'No email detected. Recruiters must have a way to contact you.',
            'Add your professional email (e.g., name@gmail.com) at the very top.')

    if not contact['phones']:
        add('critical', 'Contact',
            'Missing Phone Number',
            'Phone number not found. Many recruiters prefer a quick call.',
            'Add your phone number with country code e.g., +91-9876543210.')

    # High
    if not contact['linkedin']:
        add('high', 'Contact',
            'Add LinkedIn Profile URL',
            '87% of recruiters search LinkedIn before interviews.',
            'Add your LinkedIn URL: linkedin.com/in/your-name')

    if 'summary' not in sections:
        add('high', 'Content',
            'Write a Professional Summary',
            'A 3-4 line summary is the first thing a recruiter reads.',
            'Start with: "[X] years of experience in [field] specializing in [skill]. '
            'Proven track record of [achievement]."')

    if total_skills < 8:
        add('high', 'Skills',
            f'Expand Your Skills Section (only {total_skills} found)',
            'Most tech roles expect 10+ relevant skills listed.',
            'Add a dedicated Skills section listing all technologies you know: '
            'languages, frameworks, tools, databases.')

    if word_count < 300:
        add('high', 'Content',
            f'Resume Too Short ({word_count} words)',
            'Ideal resume length is 400–700 words for entry/mid-level.',
            'Expand each work experience with responsibilities, tools used, and outcomes.')

    # Medium
    if scores['experience'] < 60:
        add('medium', 'Experience',
            'Add Quantifiable Achievements',
            'Resumes with measurable results are 40% more likely to get interviews.',
            'Add numbers: "Improved API response time by 40%", "Led team of 5 engineers".')

    if not contact['github']:
        add('medium', 'Contact',
            'Add GitHub Profile',
            'Showing actual code builds credibility for technical roles.',
            'Create/maintain a GitHub with 3+ pinned projects and link it.')

    if 'projects' not in sections:
        add('medium', 'Projects',
            'Add a Projects Section',
            'Projects show practical skills, especially for freshers.',
            'List 2-3 projects: Name, Tech Stack, your role, and a GitHub/live link.')

    if scores['format'] < 60:
        add('medium', 'Format',
            'Improve Resume Structure',
            'Clear sections help both ATS and human reviewers.',
            'Use consistent section headers: Summary, Experience, Education, Skills, Projects.')

    # Low
    if 'certifications' not in sections:
        add('low', 'Certifications',
            'Add Certifications',
            'Certifications validate your skills for recruiters.',
            'Add relevant certs: AWS, Google Cloud, Coursera, HackerRank, etc.')

    if scores['ats'] < 70:
        add('low', 'ATS',
            'Improve ATS Compatibility',
            'Many companies filter resumes through ATS before human review.',
            'Use standard section names, avoid tables/columns, use keywords from job postings.')

    # Sort by priority
    priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
    improvements.sort(key=lambda x: priority_order.get(x['priority'], 4))
    return improvements


# ─────────────────────────────────────────────────────────────────────────────
# Strengths & Weaknesses
# ─────────────────────────────────────────────────────────────────────────────

def _identify_strengths(scores, skills, experience) -> list:
    strengths = []
    total_skills = len(_all_found_skills(skills))

    if scores['overall'] >= 70:
        strengths.append('Strong overall resume presentation')
    if total_skills >= 10:
        strengths.append(f'Diverse tech stack with {total_skills} identified skills')
    elif total_skills >= 5:
        strengths.append(f'Solid technical foundation with {total_skills} skills')
    if experience['action_verbs_count'] >= 6:
        strengths.append('Excellent use of strong action verbs')
    if experience['quantifiable_achievements'] >= 3:
        strengths.append('Outstanding quantifiable achievements with measurable impact')
    if scores['education'] >= 80:
        strengths.append('Strong academic background')
    if scores['format'] >= 75:
        strengths.append('Well-structured and ATS-friendly format')
    if scores['ats'] >= 75:
        strengths.append('Good ATS keyword coverage')
    if skills.get('soft'):
        strengths.append(f"Good soft skills: {', '.join(skills['soft'][:3])}")

    return strengths if strengths else ['Resume received — run analysis for full evaluation']


def _identify_weaknesses(improvements) -> list:
    high_priority = [i for i in improvements if i['priority'] in ('critical', 'high')]
    return [i['title'] for i in high_priority[:5]]


# ─────────────────────────────────────────────────────────────────────────────
# Job Description Matching
# ─────────────────────────────────────────────────────────────────────────────

def _match_job(resume_lower: str, resume_skills: dict, resume_keywords: list,
               job_description: str) -> dict:
    job_lower = job_description.lower()
    job_words = set(re.findall(r'\b[a-z][a-z+#.\-]{2,}\b', job_lower)) - _STOP_WORDS

    # Skill matching
    found_skills_flat = set(s.lower() for s in _all_found_skills(resume_skills))
    matching_skills = []
    missing_skills = []

    for skill in ALL_SKILLS_FLAT:
        skill_l = skill.lower()
        pattern = r'\b' + re.escape(skill_l) + r'\b'
        if re.search(pattern, job_lower):
            if re.search(pattern, resume_lower):
                matching_skills.append(skill)
            else:
                missing_skills.append(skill)

    # Keyword overlap
    resume_word_set = set(resume_keywords)
    keyword_overlap = list(resume_word_set & job_words)

    # Score calculation
    total_job_skills = len(matching_skills) + len(missing_skills)
    if total_job_skills > 0:
        skill_match_pct = int(len(matching_skills) / total_job_skills * 100)
    else:
        skill_match_pct = 0

    keyword_bonus = min(30, len(keyword_overlap) * 2)
    match_score = min(100, skill_match_pct + keyword_bonus)

    suggestions = []
    if missing_skills:
        top_missing = ', '.join(missing_skills[:5])
        suggestions.append(f'Learn or add these in-demand skills: {top_missing}')
    suggestions.append('Mirror exact phrases from the job description in your summary')
    suggestions.append('Use the same job title from the posting in your resume header')
    suggestions.append('Tailor bullet points to highlight experience mentioned in the JD')
    if keyword_overlap:
        suggestions.append(f'Good keyword alignment: {", ".join(keyword_overlap[:6])}')

    return {
        'score': match_score,
        'matching_skills': matching_skills[:12],
        'missing_skills': missing_skills[:12],
        'keyword_overlap': keyword_overlap[:15],
        'suggestions': suggestions[:5],
    }
