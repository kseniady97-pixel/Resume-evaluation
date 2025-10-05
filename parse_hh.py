import requests
from bs4 import BeautifulSoup


def get_html(url: str):
    """Скачивает HTML по ссылке"""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response


def safe_text(soup, selector, attrs=None):
    """Безопасное извлечение текста"""
    el = soup.find(selector, attrs or {})
    return el.get_text(strip=True) if el else "Не найдено"


def extract_vacancy_data(html: str) -> str:
    """Парсит данные вакансии"""
    soup = BeautifulSoup(html, 'html.parser')

    title = safe_text(soup, 'h1')
    salary = safe_text(soup, 'span', {'data-qa': 'vacancy-salary'})
    company = safe_text(soup, 'a', {'data-qa': 'vacancy-company-name'})
    description = soup.find('div', {'data-qa': 'vacancy-description'})
    description_text = description.get_text(separator="\n").strip() if description else "Описание не найдено"

    markdown = f"# {title}\n\n"
    markdown += f"**Компания:** {company}\n\n"
    markdown += f"**Зарплата:** {salary}\n\n"
    markdown += f"## Описание\n\n{description_text}"

    return markdown.strip()


def parse_experience(item) -> str | None:
    """Парсит один блок опыта работы"""
    try:
        period = item.find('div', class_='bloko-column_s-2').text.strip()
        duration = item.find('div', class_='bloko-text').text.strip()
        period = period.replace(duration, f" ({duration})")
        company = item.find('div', class_='bloko-text_strong').text.strip()
        position = item.find('div', {'data-qa': 'resume-block-experience-position'}).text.strip()
        description = item.find('div', {'data-qa': 'resume-block-experience-description'}).text.strip()
        return f"**{period}**\n\n*{company}*\n\n**{position}**\n\n{description}\n"
    except Exception:
        return None


def extract_resume_data(html: str) -> str:
    """Парсит данные резюме"""
    soup = BeautifulSoup(html, 'html.parser')

    name = safe_text(soup, 'h2', {'data-qa': 'bloko-header-1'})
    gender_age = safe_text(soup, 'p')
    location = safe_text(soup, 'span', {'data-qa': 'resume-personal-address'})
    job_title = safe_text(soup, 'span', {'data-qa': 'resume-block-title-position'})
    job_status = safe_text(soup, 'span', {'data-qa': 'job-search-status'})

    experiences = []
    experience_section = soup.find('div', {'data-qa': 'resume-block-experience'})
    if experience_section:
        items = experience_section.find_all('div', class_='resume-block-item-gap')
        experiences = [exp for item in items if (exp := parse_experience(item))]

    skills = []
    skills_section = soup.find('div', {'data-qa': 'skills-table'})
    if skills_section:
        skills = [tag.text.strip() for tag in skills_section.find_all('span', {'data-qa': 'bloko-tag__text'})]

    markdown = f"# {name}\n\n"
    markdown += f"**{gender_age}**\n\n"
    markdown += f"**Местоположение:** {location}\n\n"
    markdown += f"**Должность:** {job_title}\n\n"
    markdown += f"**Статус:** {job_status}\n\n"

    markdown += "## Опыт работы\n\n"
    markdown += "\n".join(experiences) if experiences else "Опыт работы не найден.\n"

    markdown += "\n## Ключевые навыки\n\n"
    markdown += "\n".join(f"- {s}" for s in skills) if skills else "Навыки не указаны.\n"

    return markdown.strip()