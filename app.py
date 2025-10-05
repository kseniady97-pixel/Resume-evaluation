import streamlit as st
import os
from openai import OpenAI
from urllib.parse import urlparse
from parse_hh import get_html, extract_vacancy_data, extract_resume_data

# Клиент OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """
Проскорь кандидата, насколько он подходит для данной вакансии.

1. Сначала напиши короткий анализ.
2. Отдельно оцени качество заполнения резюме (понятно ли, с какими задачами сталкивался кандидат и каким образом их решал?).
3. Дай итоговую оценку от 1 до 10, учитывая оба критерия.
""".strip()


def request_gpt(system_prompt, user_prompt):
    """Запрос в OpenAI API"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=800,
        temperature=0,
    )
    return response.choices[0].message.content


@st.cache_data(ttl=3600)
def parse_vacancy(url):
    job_html = get_html(url).text
    return extract_vacancy_data(job_html)


@st.cache_data(ttl=3600)
def parse_resume(url):
    resume_html = get_html(url).text
    return extract_resume_data(resume_html)


# --- UI ---
st.title("📊 CV Scoring App")

job_url = st.text_input("Ссылка на вакансию:")
cv_url = st.text_input("Ссылка на резюме:")

if st.button("Проанализировать соответствие"):
    if not job_url or not cv_url:
        st.warning("Введите обе ссылки.")
    elif not (urlparse(job_url).scheme and urlparse(cv_url).scheme):
        st.error("Некорректный формат ссылки.")
    else:
        with st.spinner("Парсим данные и отправляем в GPT..."):
            try:
                job_text = parse_vacancy(job_url)
                resume_text = parse_resume(cv_url)

                # Покажем распарсенные данные для проверки
                with st.expander("📄 Вакансия (распарсено)"):
                    st.markdown(job_text)

                with st.expander("👤 Резюме (распарсено)"):
                    st.markdown(resume_text)

                prompt = f"# ВАКАНСИЯ\n{job_text}\n\n# РЕЗЮМЕ\n{resume_text}"
                response = request_gpt(SYSTEM_PROMPT, prompt)

                st.subheader("✅ Результат анализа")
                st.markdown(response)

            except Exception as e:
                st.error(f"Ошибка при обработке: {e}")