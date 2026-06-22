"""AI enhancement — priority: OpenRouter → Gemini → rule-based fallback."""

import os
import re


def generate_ai_summary(resume_text: str, analysis: dict) -> str:
    # 1. OpenRouter (OpenAI-compatible, many models available)
    or_key = os.environ.get('OPENROUTER_API_KEY', '')
    if or_key:
        try:
            return _openrouter_summary(resume_text, analysis, or_key)
        except Exception:
            pass

    # 2. Google Gemini
    gem_key = os.environ.get('GEMINI_API_KEY', '')
    if gem_key:
        try:
            return _gemini_summary(resume_text, analysis, gem_key)
        except Exception:
            pass

    # 3. Rule-based fallback
    return _rule_based_summary(analysis)


# ── OpenRouter ────────────────────────────────────────────────────────────────

def _openrouter_summary(resume_text: str, analysis: dict, api_key: str) -> str:
    import requests

    scores = analysis['scores']
    skills = analysis['skills']
    all_skills = []
    for v in skills.values():
        all_skills.extend(v)

    prompt = f"""You are an expert resume career coach. Analyze this resume data and provide:
1. A 3-sentence professional summary the candidate can use on LinkedIn or their resume header
2. Top 3 specific, actionable improvements
3. One key strength that makes this candidate stand out

Resume Score: {scores['overall']}/100
ATS Score: {scores['ats']}/100
Skills Found: {', '.join(all_skills[:15])}
Experience Score: {scores['experience']}/100
Education Score: {scores['education']}/100

Resume Text (first 1500 chars):
{resume_text[:1500]}

Keep the response concise, actionable, and professional. Format as plain text, no markdown."""

    model = os.environ.get('OPENROUTER_MODEL', 'meta-llama/llama-3.1-8b-instruct:free')

    resp = requests.post(
        'https://openrouter.ai/api/v1/chat/completions',
        headers={
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
            'HTTP-Referer': 'http://localhost:5000',
            'X-Title': 'AI Resume Analyzer - Sqrock IT Solution',
        },
        json={
            'model': model,
            'messages': [
                {'role': 'system', 'content': 'You are a professional resume coach who gives concise, actionable career advice.'},
                {'role': 'user',   'content': prompt},
            ],
            'max_tokens': 512,
            'temperature': 0.7,
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()['choices'][0]['message']['content'].strip()


# ── Google Gemini ─────────────────────────────────────────────────────────────

def _gemini_summary(resume_text: str, analysis: dict, api_key: str) -> str:
    from google import genai

    model_name = os.environ.get('GEMINI_MODEL', 'gemini-2.5-flash-preview-05-20')
    client = genai.Client(api_key=api_key)

    scores = analysis['scores']
    skills = analysis['skills']
    all_skills = []
    for v in skills.values():
        all_skills.extend(v)

    prompt = f"""You are an expert resume career coach. Analyze this resume and provide:
1. A 3-sentence professional summary the candidate can use
2. Top 3 specific improvements needed
3. What makes this candidate stand out

Resume Score: {scores['overall']}/100
ATS Score: {scores['ats']}/100
Skills Found: {', '.join(all_skills[:15])}

Resume Text (first 1500 chars):
{resume_text[:1500]}

Keep the response concise, actionable, and professional. Format as plain text."""

    response = client.models.generate_content(model=model_name, contents=prompt)
    return response.text.strip()


# ── Rule-based fallback ───────────────────────────────────────────────────────

def _rule_based_summary(analysis: dict) -> str:
    scores     = analysis['scores']
    skills     = analysis['skills']
    experience = analysis['experience']
    education  = analysis['education']

    all_skills = []
    for v in skills.values():
        all_skills.extend(v)

    top_skills = all_skills[:6]
    years      = experience.get('estimated_years', 0)
    degree     = education.get('highest_degree', '')
    overall    = scores['overall']

    lines = []

    if years > 0:
        lines.append(f"This resume presents a candidate with approximately {years} year(s) of experience.")
    else:
        lines.append("This resume presents a motivated professional ready to contribute.")

    if top_skills:
        lines.append(f"Key technical strengths include {', '.join(top_skills[:4])}.")

    if overall >= 75:
        lines.append("The resume is well-structured and competitive for most job applications.")
    elif overall >= 55:
        lines.append("The resume shows potential but needs targeted improvements to stand out.")
    else:
        lines.append("Significant improvements are recommended to make this resume competitive.")

    if degree:
        degree_label = {'phd': 'a PhD', 'masters': "a Master's degree",
                        'bachelors': "a Bachelor's degree", 'diploma': 'a Diploma'}.get(degree, 'a degree')
        lines.append(f"The candidate holds {degree_label}, providing a solid academic foundation.")

    if scores['ats'] < 60:
        lines.append("ATS compatibility needs improvement — add standard section headers and more keywords.")
    elif scores['ats'] >= 80:
        lines.append("Good ATS compatibility — this resume should pass automated screening systems.")

    return ' '.join(lines)
